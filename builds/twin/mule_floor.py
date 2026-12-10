"""The mule's floor, motors inside on the steel brackets (B): the plate everything screws to (2026-11-29).

**Superseded 2026-12-06** by mule_floor_thick.py: this plate sags between the axles (Zach). Kept: the thick floor builds its top from it.

Zach, 2026-11-29: "what can you send as a print for this week the base plate and shelf ? ... an overnight print is doable tonighy", after
"we dont need to optimize before we made a working model ... we want a model that fails quick and is easy to measure". So the floor is
printed now and is its own test; the bracket coupon the interface table planned (process/checks/interfaces/2026-11-29-mule-floor.md)
folds into it: the same stall, pull, drop and run, on the real floor.

What the robot needs from it: hold the four brackets (and so the motors and wheels) square and level, carry every box on the modular
floor's pattern, and take the shelf's feet; survive the gauge drops (15 and 30 cm) without cracking at the brackets. What would kill it:
the brackets' holes not lining up, a crack from a bracket hole in a drop (the 2.6 plate carries four motors at its ends), the plate
lifting at the corners on the printer (L24), a box's screw spot with no hole under it.

The shape: a 2.6 plate, 250 x 139.5 (the brain box planner's cap), corners R3.
  boxes      5.1 holes every 15 (the modular floor, tested 11-08 to 11-22), rows from 7.5 off the front edge (mule_fit.LAT_X): none
             under the brackets' bases, none whose wall would break at an edge (the rear column at 247.5, the rows at +-67.5)
  brackets   four 4.0 holes each (an M3 through the bracket's 3.5): 30.1 apart across (his J 34 and M 3.4 read 30.5 and 29.7; 4.0 takes
             either), 24.2 along (his K 27.7), the back row 8.05 in from the base's back edge (his L 6.3), the base 40 deep (his B), flush
             with the floor's ends and sides. M3 x 8, head on the base, nut under the floor; driven before the motor goes on the bracket
  shelf      its four feet's holes are 3.5 (an M3 x 12 up from under the floor; a 5.1 hole would leave the head 0.3 to bear on)
Frame: the mule fit's (x 0..250 from the front, y across, z up from the underside). * = picked.

    python builds/twin/mule_floor.py          # build, check, export out/print-mule/mule_floor.stl
    python builds/twin/mule_floor.py check    # the checks only
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import cadquery as cq
import config
from peg_test import rect, cyl, vol, FLOOR, PITCH
import hole_walls as HW
import mule_fit as MU
import pi_shelf as PS

L_X, HALF_Y = MU.CAP[0], MU.HW                 # 250 x 139.5
R_CORNER = 3.0                                 # * as the rig lid after L26
HOLE = 5.1                                     # the modular floor's hole (his 5.1 peg fit)
BR_HOLE = 4.0                                  # * an M3 through the bracket's 3.5, 0.5 of slack each way for his 0.8 spread
BR_ACROSS = 30.1                               # * between his J (30.5) and M (29.7) readings of the centres across
BR_ALONG = 24.2                                # his K 27.7 less the 3.5 holes
BR_BACK = 6.3 + 3.5 / 2                        # his L: the back edge to the nearest hole's edge, so 8.05 to its centre
FOOT_HOLE = 3.5                                # the tested M3 pass (print-on-k2 section 5)
EDGE_WALL = 1.0 + 0.02                         # hole_walls' ring, mouth 0


def bracket_holes():
    """(x, y) of the 16 bracket holes"""
    out = []
    for ax in MU.AX:
        for s in (1, -1):
            back = MU.HW - MU.BR_D                  # the base's back edge, 29.75 across
            for dy in (BR_BACK, BR_BACK + BR_ALONG):
                for dx in (-BR_ACROSS / 2, BR_ACROSS / 2):
                    out.append((ax + dx, s * (back + dy)))
    return out


def bracket_bases():
    """(x0, x1, y0, y1) of the four brackets' bases on the floor"""
    out = []
    for ax in MU.AX:
        for s in (1, -1):
            y0, y1 = sorted((s * (MU.HW - MU.BR_D), s * MU.HW))
            out.append((ax - MU.BR_W / 2, ax + MU.BR_W / 2, y0, y1))
    return out


def lattice_holes():
    """the modular floor's 5.1 holes this plate keeps: on the lattice, clear of the brackets' bases, whole at the edges"""
    keep = []
    i = 0
    while MU.LAT_X + i * PITCH < L_X:
        x = MU.LAT_X + i * PITCH; i += 1
        for j in range(-6, 7):
            y = 7.5 + j * PITCH
            r = HOLE / 2 + EDGE_WALL
            if x - r < 0 or x + r > L_X or abs(y) + r > HALF_Y:
                continue
            if any(a - r < x < b + r and c - r < y < d + r for a, b, c, d in bracket_bases()):
                continue
            keep.append((x, y))
    return keep


def floor(lat=None, brackets=None, feet=None):
    lat = lattice_holes() if lat is None else lat
    brackets = bracket_holes() if brackets is None else brackets
    feet = PS.FEET if feet is None else feet
    F = rect(0, L_X, -HALF_Y, HALF_Y, 0, FLOOR).edges('|Z').fillet(R_CORNER)
    for x, y in lat:
        F = F.cut(cyl(FOOT_HOLE if any(abs(x - a) < 0.01 and abs(y - b) < 0.01 for a, b in feet) else HOLE, -1, FLOOR + 1, x, y))
    for x, y in brackets:
        F = F.cut(cyl(BR_HOLE, -1, FLOOR + 1, x, y))
    return F


def holes():
    lat = lattice_holes()
    out = [(x, y, FOOT_HOLE if (x, y) in [(a, b) for a, b in PS.FEET] else HOLE, 0.0, FLOOR) for x, y in lat]
    return out + [(x, y, BR_HOLE, 0.0, FLOOR) for x, y in bracket_holes()]


def layout_spots(kind='B'):
    """every screw or peg spot of every box standing on the floor in the fit's layout (out/mule_layout.json, written by mule_fit.py)"""
    p = os.path.join(config.TWIN_OUT, 'mule_layout.json')
    if not os.path.isfile(p) or os.path.getmtime(p) < os.path.getmtime(os.path.join(HERE, 'mule_fit.py')):
        return None
    L = json.load(open(p))
    U = {u['key']: u for u in MU.units()}
    import brain_planner as BP
    out = []
    for e in L[kind]:
        if e.get('on') or e['key'] not in U:
            continue
        for s in U[e['key']]['sites']:
            q = BP.rot_pt(s, e['r']); out.append(('%s-%d' % (e['key'], e['i']), e['x'] + q[0], e['y'] + q[1]))
    return out


def check(quiet=False):
    """each check with its control. Returns the number failed"""
    bad = 0
    def ok(what, good, got=''):
        nonlocal bad
        bad += not good
        print(('PASS ' if good else 'FAIL ') + what + (': ' + got if got else ''))
    F = floor()
    hb = HW.walls(F, holes(), 'mule floor: every hole', mouth=0.0, quiet=quiet)
    ok('every hole keeps its wall', not hb, '%d holes' % len(holes()))
    edge = floor(lat=lattice_holes() + [(247.5, 7.5)])
    ok('control: a 5.1 hole at 247.5, 2.5 off the rear edge, breaks its wall',
       bool(HW.walls(edge, holes() + [(247.5, 7.5, HOLE, 0.0, FLOOR)], 'control', mouth=0.0, quiet=True)))
    # the brackets: four holes each, on his numbers, inside each base, and the bracket's 3.5 holes inside the floor's 4.0 for either reading
    bh = bracket_holes(); bases = bracket_bases()
    inside = all(any(a + 2 < x < b - 2 and c + 2 < y < d - 2 for a, b, c, d in bases) for x, y in bh)
    ok('16 bracket holes, four under each base, each 2 or more inside its edges', len(bh) == 16 and inside)
    slack = (BR_HOLE - 3.0) / 2 + (3.5 - 3.0) / 2
    worst = max(abs(30.5 - BR_ACROSS), abs(29.7 - BR_ACROSS)) / 2
    ok('an M3 passes the bracket and the floor at either reading of the centres across', worst <= slack, 'off by up to %.2f, slack %.2f' % (worst, slack))
    worst2 = max(abs(30.5 - (BR_ACROSS + 2)), abs(29.7 - (BR_ACROSS + 2))) / 2
    ok('control: the holes drawn 2 wider apart (a 31-or-32 mix-up) would not take an M3', worst2 > slack, 'off by %.2f' % worst2)
    # no 5.1 hole under a bracket's base (its plate would sit over a hole and a hole could meet a bracket hole)
    under = [(x, y) for x, y in lattice_holes() if any(a < x < b and c < y < d for a, b, c, d in bases)]
    ok('no lattice hole under a bracket\'s base', not under, str(under[:3]))
    # the shelf's feet: 3.5 holes where pi_shelf puts them
    lat = lattice_holes()
    ok('the shelf\'s four feet land on 3.5 holes', all((x, y) in lat for x, y in PS.FEET), str(PS.FEET))
    # every box standing on the floor has a hole under each of its spots
    spots = layout_spots('B')
    if spots is None:
        ok('every box on the floor has a hole under each spot', False, 'run mule_fit.py first (out/mule_layout.json missing or stale)')
    else:
        holes5 = [(x, y) for x, y in lat if (x, y) not in [(a, b) for a, b in PS.FEET]]
        miss = [n for n, x, y in spots if not any(abs(x - a) < 0.05 and abs(y - b) < 0.05 for a, b in holes5)]
        ok('every box on the floor has a 5.1 hole under each spot', not miss, '%d spots, missing: %s' % (len(spots), sorted(set(miss))))
        shifted = [(n, x + 7.5, y) for n, x, y in spots]
        miss2 = [n for n, x, y in shifted if not any(abs(x - a) < 0.05 and abs(y - b) < 0.05 for a, b in holes5)]
        ok('control: the same boxes 7.5 along miss their holes', bool(miss2))
    # the plate on the bed: flat, nothing hangs
    return bad


def main(argv):
    bad = check()
    if argv[1:2] == ['check']:
        return bad
    from export import write_stl, health
    out = os.path.join(config.TWIN_OUT, 'print-mule'); os.makedirs(out, exist_ok=True)
    p = os.path.join(out, 'mule_floor.stl')
    write_stl(floor().val().wrapped, p, lin=0.02, ang=0.2)
    good, msg = health(p)
    print('mesh report:', 'ok' if good else 'BAD', msg)
    print('holes: %d lattice (%d of them 3.5 for the shelf\'s feet), %d bracket' % (len(lattice_holes()), len(PS.FEET), len(bracket_holes())))
    return bad + (not good)


if __name__ == '__main__':
    sys.exit(main(sys.argv))
