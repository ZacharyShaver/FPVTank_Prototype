"""A torque arm for the mule's gearmotors: my pick for the overnight plate's spare corner (2026-11-29).

Zach, 2026-11-29: "please add in an additional piece. it can be literally whatever you want and make any tests for me to run within
reason. use this as a chance to test something you want to test, figure out something you have been wondering about".

What I've been wondering about: how strong these motors really are. The seller's table gives 0.22 N m at stall at 12 V for the 330 rpm
ratio; the sim's motor is 1.0 N m (L39), about five times that, and every push, step, hill and tow reading I've given rides on it. The
week plan's stall pull winds string round the tyre, whose radius squashes and whose string slips; this arm puts the force at a radius
that doesn't change. It also settles which ratio the new motors are (one photographed reads 176 RPM): their free speed, filmed, and the
encoder's counts for one turn of the arm by hand.

The shape: an arm 8 thick, 12 wide, lying flat to print, a hub with a D-bore that slides onto the motor's D-shaft (no screw: the flat
carries the torque). Holes at 25, 50 and 75 from the shaft's centre for a string or the luggage scale's hook; a tooth on one edge at
75 along, for pressing on a kitchen scale's pan. Two arms: the bore 0.10 a side over the shaft (one notch at the tip) and 0.15 (two
notches), so one fits whichever way the shaft's flat measures. 0.10 a side is the tested small square seat (10-10: "good"; 0.05 tore).

Frame: the arm along x from the shaft's centre, z up from the bed. * = picked.

    python builds/twin/torque_arm.py          # build, check, export out/print-mule/torque_arm_a.stl (0.10) and _b.stl (0.15)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import cadquery as cq
import config
from peg_test import rect, cyl, vol
import hole_walls as HW

SHAFT_D = 6.0                  # his caliper on the 176 (2026-11-11); the 330's drawing agrees
FLAT = 5.5                     # across the shaft's flat: the drawing's, to be his caliper before the print (the gate's row)
T, W = 8.0, 12.0               # * the arm's thickness (along the shaft) and width
HUB_R = 9.0                    # *
REACH = 82.0                   # * the tip's centre
HOLES = (25.0, 50.0, 75.0)     # * hook holes from the shaft's centre
HOLE_D = 4.0                   # * a string or the luggage scale's hook
TOOTH_X, TOOTH_DROP = 75.0, 5.0   # the kitchen-scale tooth: its point 75 along, 5 past the arm's edge
CLEAR = (0.10, 0.15)           # bore over the shaft, a side: the tested small square seat, and one looser


def arm(c, notches):
    """one arm, its shaft centre at the origin"""
    A = cyl(2 * HUB_R, 0, T).union(rect(0, REACH, -W / 2, W / 2, 0, T)).union(cyl(W, 0, T, REACH, 0))
    tooth = (cq.Workplane('XY').polyline([(TOOTH_X - 5, -W / 2 + 0.5), (TOOTH_X + 5, -W / 2 + 0.5), (TOOTH_X, -W / 2 - TOOTH_DROP)])
             .close().extrude(T))
    A = A.union(tooth)
    bore = cyl(SHAFT_D + 2 * c, -1, T + 1).intersect(rect(-10, 10, -10, FLAT - SHAFT_D / 2 + c, -1, T + 1))
    A = A.cut(bore)
    for x in HOLES:
        A = A.cut(cyl(HOLE_D, -1, T + 1, x, 0))
    for k in range(notches):                                  # which arm is which: notches in the tip's far edge
        A = A.cut(rect(REACH + W / 2 - 1.5, REACH + W / 2 + 1, W / 2 - 3 - 3 * k, W / 2 - 1.5 - 3 * k, -1, T + 1))
    return A


def plate():
    """both arms side by side as they print"""
    return arm(CLEAR[0], 1).union(arm(CLEAR[1], 2).translate((0, W + TOOTH_DROP + 6, 0)))


def check():
    bad = 0
    def ok(what, good, got=''):
        nonlocal bad
        bad += not good
        print(('PASS ' if good else 'FAIL ') + what + (': ' + got if got else ''))
    for c, n in zip(CLEAR, (1, 2)):
        A = arm(c, n)
        shaft = cyl(SHAFT_D, -2, T + 2).intersect(rect(-10, 10, -10, FLAT - SHAFT_D / 2, -2, T + 2))
        v = vol(A, shaft)
        ok('arm %.2f: the shaft (6, flat %.1f) passes the bore' % (c, FLAT), v < 0.01, '%.3f mm3' % v)
        tight = cyl(SHAFT_D + 2 * c + 0.02, -2, T + 2).intersect(rect(-10, 10, -10, FLAT - SHAFT_D / 2 + c + 0.01, -2, T + 2))
        ok('control: a shaft %.2f bigger a side reads tight' % (c + 0.01), vol(A, tight) > 0.001)
        hb = HW.walls(A, [(x, 0, HOLE_D, 0, T) for x in HOLES] + [(0, 0, SHAFT_D + 2 * c, 0, T)], 'arm %.2f holes' % c, mouth=0.0, quiet=True)
        ok('arm %.2f: every hole keeps its wall' % c, not hb, str(hb))
    ok('the holes sit at 25, 50 and 75 from the shaft\'s centre', HOLES == (25.0, 50.0, 75.0))
    return bad


def main(argv):
    bad = check()
    if argv[1:2] == ['check']:
        return bad
    from export import write_stl, health
    out = os.path.join(config.TWIN_OUT, 'print-mule'); os.makedirs(out, exist_ok=True)
    for name, c, n in (('torque_arm_a', CLEAR[0], 1), ('torque_arm_b', CLEAR[1], 2)):     # one body a file
        p = os.path.join(out, name + '.stl')
        write_stl(arm(c, n).val().wrapped, p, lin=0.02, ang=0.2)
        good, msg = health(p)
        print('mesh report %s:' % name, 'ok' if good else 'BAD', msg)
        bad += not good
    return bad


if __name__ == '__main__':
    sys.exit(main(sys.argv))
