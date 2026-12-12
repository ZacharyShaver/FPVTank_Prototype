"""The torque arm on the wheel's brass coupling, for the full-power stall pull (2026-12-06).

Why: test 3 of the Mule Test Day. The first arm (`torque_arm.py`) slid onto the bare D-shaft; at full power the shaft turned inside its PLA
D-bore and rounded it out (Zach: "lol it rounded that thing out"). It held 158 g at the tooth at 1400 us (0.116 N m) and let go near 388 g
(about 0.29 N m). This arm goes where the wheel goes: over the brass coupling, whose set screw already carries the drive, onto its hex,
held by the wheel's own screw into the coupling's end. Six flats take the torque instead of one.

The coupling, his caliper and photo (2026-12-06): a round collar 12 across next to the motor with one flush set screw, then a hex 12 across
its flats and 6 long ("B should be 6"), the end face with a threaded hole; the wheel's screw "about 4mm wide with deep threads", about 6 of
thread (his "about": an estimate the arm doesn't hang on, see SCREW_*). Being 12 across the flats, the hex's inscribed circle is the collar's
size, so the arm's hex hole slides over the collar too: there is no step to land on, and the screw pulls the arm's cap onto the end face.

The arm: the same reach as the old one (the tooth 75 from the centre, the holes at 25, 50 and 75), 8.5 thick: a 2.0 cap with the screw's
hole, then a hex pocket 6.5 deep (the hex's 6 and 0.5 over the collar, so the cap meets the end face before anything else). Two arms, the
pocket 0.10 a side over the hex (one notch at the tip) and 0.15 (two notches): the 0.10 small square seat is tested (10-10), a hex this size
in PLA isn't, so both print and he keeps the one that fits.

Prints cap face down: the pocket opens upward, nothing hangs. Frame: the coupling's axis on z, the cap's outer face at z = 0 (the bed), the
motor toward +z; the arm along +x, the tooth on its -y edge. * = picked.

    python builds/twin/torque_arm_hex.py check     # checks with controls
    python builds/twin/torque_arm_hex.py           # checks, then export out/print-mule/torque_arm_hex_a.stl (0.10) and _b.stl (0.15)
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import cadquery as cq
import config
from peg_test import rect, cyl, vol
import hole_walls as HW

HEX_AF, HEX_L = 12.0, 6.0      # his caliper 12-06: the coupling's hex across its flats, and its length
COLLAR_D = 12.0                # his "the larger circle it comes out of is 12": the round collar
SCREW_D = 4.0                  # his "about 4mm wide": the wheel's screw (an M4 by its size; the listing needs a sign-in)
SCREW_HOLE = 4.5               # * pass for it: the M3's tested 3.5 is 0.5 over; a 4.5 also passes an M3 if it's that
CAP = 2.0                      # * the cap under the screw's head: 5 - 2 = 3 of thread left in the coupling (the screw calipered 12-11: 5 under the head, not about 6)
POCKET = HEX_L + 0.5           # * the hex's 6 and 0.5 over the collar, so the cap lands on the end face
T = CAP + POCKET               # 8.5 thick
HUB_R = 11.0                   # * 3.8 of wall at the pocket's corners (the old arm's hub was 9 round a 6 bore)
W = 12.0                       # the old arm's width
REACH = 82.0                   # the tip's centre, as before
HOLES = (25.0, 50.0, 75.0)     # hook holes from the centre, as before
HOLE_D = 4.0
TOOTH_X, TOOTH_DROP = 75.0, 5.0   # the kitchen-scale tooth: its point 75 along, 5 past the arm's edge
CLEAR = (0.10, 0.15)           # pocket over the hex, a side: the tested small square seat, and one looser


def hexagon(af, z0, z1, rot=0.0):
    """a hex prism on the z axis, af across the flats, flats facing +-y when rot is 0"""
    r = af / math.sqrt(3)                                     # the corner's radius
    pts = [(r * math.cos(math.radians(60 * k + rot)), r * math.sin(math.radians(60 * k + rot))) for k in range(6)]
    return cq.Workplane('XY').workplane(offset=z0).polyline(pts).close().extrude(z1 - z0)


def coupling(z_end=CAP, grow=0.0):
    """the brass coupling as it sits in the arm: its end face at z_end, the hex then the collar toward the motor (+z)"""
    hx = hexagon(HEX_AF + 2 * grow, z_end, z_end + HEX_L)
    return hx.union(cyl(COLLAR_D + 2 * grow, z_end + HEX_L, z_end + HEX_L + 12.0))


def screw(d=SCREW_D):
    """the wheel's screw: through the cap into the coupling's end (its head sits under z 0, off the part)"""
    return cyl(d, -3.0, CAP + 4.0)


def arm(c, notches):
    """one arm, the coupling's axis at the origin"""
    A = cyl(2 * HUB_R, 0, T).union(rect(0, REACH, -W / 2, W / 2, 0, T)).union(cyl(W, 0, T, REACH, 0))
    tooth = (cq.Workplane('XY').polyline([(TOOTH_X - 5, -W / 2 + 0.5), (TOOTH_X + 5, -W / 2 + 0.5), (TOOTH_X, -W / 2 - TOOTH_DROP)])
             .close().extrude(T))
    A = A.union(tooth)
    A = A.cut(hexagon(HEX_AF + 2 * c, CAP, T + 1))            # the pocket, open toward the motor; overruns the top face
    A = A.cut(cyl(SCREW_HOLE, -1, CAP + 1))                   # the screw's hole through the cap, overrunning into the pocket
    for x in HOLES:
        A = A.cut(cyl(HOLE_D, -1, T + 1, x, 0))
    for k in range(notches):                                  # which arm is which: notches in the tip's far edge
        A = A.cut(rect(REACH + W / 2 - 1.5, REACH + W / 2 + 1, W / 2 - 3 - 3 * k, W / 2 - 1.5 - 3 * k, -1, T + 1))
    return A


def check():
    bad = 0
    def ok(what, good, got=''):
        nonlocal bad
        bad += not good
        print(('PASS ' if good else 'FAIL ') + what + (': ' + got if got else ''))
    for c, n in zip(CLEAR, (1, 2)):
        A = arm(c, n)
        v = vol(A, coupling())
        ok('arm %.2f: the coupling (hex %g AF x %g, collar %g) sits in the pocket, its end on the cap' % (c, HEX_AF, HEX_L, COLLAR_D), v < 0.01, '%.3f mm3' % v)
        ok('control: a hex %.2f bigger a side reads tight' % (c + 0.01), vol(A, coupling(grow=c + 0.01)) > 0.001)
        ok('control: the coupling 0.2 further in hits the cap', vol(A, coupling(z_end=CAP - 0.2)) > 0.001)
        # the cap meets the end face: the pocket's floor is the coupling's end, nothing stops it first
        ok('arm %.2f: nothing in the pocket stops the coupling before its end meets the cap' % c, POCKET > HEX_L and COLLAR_D <= HEX_AF + 2 * c)
        v = vol(A, screw())
        ok('arm %.2f: the wheel\'s screw (%g) passes the cap' % (c, SCREW_D), v < 0.01, '%.3f mm3' % v)
        ok('control: a %.1f screw reads tight' % (SCREW_HOLE + 0.1), vol(A, screw(SCREW_HOLE + 0.1)) > 0.001)
        corner = (HEX_AF + 2 * c) / math.sqrt(3)
        ok('arm %.2f: the hub keeps 3 of wall past the pocket\'s corners' % c, HUB_R - corner >= 3.0, '%.2f' % (HUB_R - corner))
        hb = HW.walls(A, [(x, 0, HOLE_D, 0, T) for x in HOLES] + [(0, 0, SCREW_HOLE, 0, CAP)], 'hex arm %.2f holes' % c, mouth=0.0, quiet=True)
        ok('arm %.2f: every hole keeps its wall' % c, not hb, str(hb))
    ok('the holes and the tooth sit at 25, 50 and 75 from the centre, as on the old arm', HOLES == (25.0, 50.0, 75.0) and TOOTH_X == 75.0)
    ok('screw left in the thread: about %.1f of its 6 (his "about")' % (6.0 - CAP), 6.0 - CAP >= 3.0)
    return bad


def view():
    """a 3D page: the new arm on the coupling, the old arm on the bare shaft (before), the motor, the screw and the scale's pan.
    The gearbox face 9 past the collar is for the picture only (his D, not used by the arm)."""
    import json, base64
    import torque_arm as OLD
    def mesh(part, tol=0.05):
        vs, ts = part.val().tessellate(tol, 0.3)
        import numpy as np
        p = np.array([(v.x, v.y, v.z) for v in vs], '<f4').ravel()
        i = np.array(ts, '<u4').ravel()
        return base64.b64encode(p.tobytes()).decode(), base64.b64encode(i.tobytes()).decode()
    gb_z = CAP + HEX_L + 12.0 + 9.0                             # the coupling's 18, then his D 9 to the gearbox face
    parts = dict(
        arm=(mesh(arm(CLEAR[0], 1)), '#8b939c'),
        old=(mesh(OLD.arm(OLD.CLEAR[0], 1).translate((0, 0, gb_z - 20.0 + 1.0))), '#c0504d'),
        coupling=(mesh(coupling()), '#c9a23c'),
        shaft=(mesh(cyl(6.0, gb_z - 20.0, gb_z)), '#9aa0a6'),
        gearbox=(mesh(cyl(37.0, gb_z, gb_z + 22.0)), '#4a6a8f'),
        screw=(mesh(cyl(7.0, -2.5, 0).union(cyl(SCREW_D, 0, CAP + 4.0))), '#30343a'),
        pan=(mesh(rect(55, 150, -W / 2 - TOOTH_DROP - 3, -W / 2 - TOOTH_DROP, -40, 40)), '#d7d9db'))
    tpl = open(os.path.join(HERE, 'torque_arm_hex_view_template.html'), encoding='utf-8').read()
    pub = os.path.join(config.TWIN_OUT, 'print-mule', 'hex-arm-view'); os.makedirs(pub, exist_ok=True)
    p = os.path.join(pub, 'index.html')
    open(p, 'w', encoding='utf-8').write(tpl.replace('/*DATA*/', 'window.PARTS=' + json.dumps(parts) + ';'))
    print('wrote', p)


def main(argv):
    if argv[1:2] == ['view']:
        view()
        return 0
    bad = check()
    if argv[1:2] == ['check']:
        return bad
    from export import write_stl, health
    out = os.path.join(config.TWIN_OUT, 'print-mule'); os.makedirs(out, exist_ok=True)
    for name, c, n in (('torque_arm_hex_a', CLEAR[0], 1), ('torque_arm_hex_b', CLEAR[1], 2)):     # one body a file, cap face on the bed
        p = os.path.join(out, name + '.stl')
        write_stl(arm(c, n).val().wrapped, p, lin=0.02, ang=0.2)
        good, msg = health(p)
        print('mesh report %s:' % name, 'ok' if good else 'BAD', msg)
        bad += not good
    return bad


if __name__ == '__main__':
    sys.exit(main(sys.argv))
