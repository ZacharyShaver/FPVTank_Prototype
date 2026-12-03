"""A printed thread for the desk clamp's screw, and its test piece (2026-12-01).

Zach, 2026-12-01: "design a nice clamp for me that fits the front part of the bench so i can clamp it to my desk". Offered an M3 x 20
and nut (tested parts) or a big printed screw (untested), he picked "big screw actually". No printed thread has been tested on the K2,
so this test piece prints first (CLAUDE.md: a rule carries what it was tested on), while he measures the desk (the clamp's sheet,
process/measure-sheets/2026-12-01-desk-clamp-sheet.png).

What the clamp needs from the thread: it turns by hand from finger-loose to tight in a few turns; it holds the squeeze while the motor
runs and stalls on the bench; it survives being tightened hard by hand, again and again. What would kill it: binding (too tight to turn
by hand at the start), stripping or skipping a turn when tightened hard, or so much wobble the screw's tip walks off its pad.

The thread: 14 across, pitch 3, right-handed, flanks at 45 degrees (90 included, not ISO's 60, so with the axis upright neither flank
overhangs more than 45 degrees), crest and root flats 0.5, so 1.0 deep. A nut's thread is the screw's with every radius grown by c:
c = 0.20, 0.30 and 0.40 (one, two, three notches on the bar's edge). The bracket sits round the tested 0.15 a side slide (21 mm across,
print-on-k2 section 5) plus a layer's stepping on a 45 degree flank. For a clamp, loose is fine and tight is the failure, so it leans loose.

The test piece, as it prints: a thumbscrew (a knob 32 across, scalloped, flat on the bed; 24 of thread up, a chamfered tip) and a bar of
three nuts, 10 tall (3.3 turns), holes upright, both mouths chamfered.

Frame: the screw's axis on z, z 0 on the bed. * = picked.

    python builds/twin/print_thread.py          # build, check, export out/print-desk-clamp/thread_screw.stl and thread_nuts.stl
    python builds/twin/print_thread.py check    # the checks only
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import cadquery as cq
import numpy as np
import config
from peg_test import rect, cyl, vol
import hole_walls as HW

D, P = 14.0, 3.0                       # * across the crests, and the pitch
FLAT = 0.5                             # * crest and root flats
DEPTH = (P - 2 * FLAT) / 2             # 1.0: with 45 degree flanks each flank runs as far along the axis as it is deep
R_MAJ, R_MIN = D / 2, D / 2 - DEPTH    # 7.0, 6.0
SECTION_N = 360                        # the cross-section's points, one a degree (0.0003 off the true crest)
CLEAR = (0.20, 0.30, 0.40)             # * a nut's radial clearance, one to three notches
KNOB_D, KNOB_T = 32.0, 8.0             # * the thumbscrew's knob
SCALLOPS, SCALLOP_D = 10, 7.0          # * finger grips round the knob
THREAD_L = 24.0                        # * thread above the knob
TIP = 1.5                              # the tip's 45 degree lead-in
NUT_T = 10.0                           # * 3.3 turns
NUT_PITCH, NUT_W = 25.0, 25.0          # * nut centres along the bar, and the bar's width
MOUTH = 0.6                            # the nut's mouth chamfer, both faces (the bed face also eats the first layer's squash)
NOTCH = 1.5                            # notch depth on the bar's long edge


def radius(u):
    """the thread's radius at axial distance u from the nearest crest: the crest flat, a 45 degree flank, the root flat"""
    a = abs((u + P / 2) % P - P / 2)
    if a <= FLAT / 2:
        return R_MAJ
    if a <= FLAT / 2 + DEPTH:
        return R_MAJ - (a - FLAT / 2)
    return R_MIN


def threaded(grow, z0, z1):
    """a threaded rod from z0 to z1, every radius grown by `grow`, right-handed, its crest at angle 0 at z = 0 (so every rod shares one
    phase wherever it starts). Built as its cross-section twisted one turn a pitch: one sweep, no boolean.
    2026-12-01: the first build swept the tooth along a helix and fused it with a core cylinder. OCC's exact fuse kept the tooth alone
    (838 of 3,460 mm3) or left two solids, depending on the length, and the fit checks passed on it. rod_volume() in check() guards it"""
    # built from z 0 with its crest at angle 0, then turned and lifted into place, so the phase is set in one line. (A rod twisted up
    # from a raised workplane comes out the same; an apparent third-of-a-turn error on 12-01 was Workplane.section(z) slicing relative
    # to the workplane's height, not absolute. polar() slices at absolute z)
    pts = []
    for k in range(SECTION_N):
        th = 2 * math.pi * k / SECTION_N
        r = radius(P * th / (2 * math.pi)) + grow
        pts.append((r * math.cos(th), r * math.sin(th)))
    rod = cq.Workplane('XY').polyline(pts).close().twistExtrude(z1 - z0, 360.0 * (z1 - z0) / P)
    return rod.rotate((0, 0, 0), (0, 0, 1), 360.0 * z0 / P).translate((0, 0, z0))


def rod_volume(grow, length):
    """what a threaded rod of this length should hold: the core plus the tooth outside it (Pappus, its trapezoid's centroid)"""
    r_min = R_MIN + grow
    a, b = FLAT + 2 * DEPTH, FLAT                             # the tooth's width at its root and crest
    area = (a + b) / 2 * DEPTH
    r_c = r_min + DEPTH * (a + 2 * b) / (3 * (a + b))
    return math.pi * r_min ** 2 * length + area * 2 * math.pi * r_c * length / P


def screw(knob_d=KNOB_D, knob_t=KNOB_T, thread_l=THREAD_L, scallops=SCALLOPS):
    """the thumbscrew as it prints: knob on the bed, thread up, a 45 degree lead-in at the tip"""
    knob = cyl(knob_d, 0, knob_t)
    for k in range(scallops):
        a = 2 * math.pi * k / scallops
        knob = knob.cut(cyl(SCALLOP_D, -1, knob_t + 1, (knob_d / 2 + 1.2) * math.cos(a), (knob_d / 2 + 1.2) * math.sin(a)))
    knob = knob.faces('>Z').edges().chamfer(0.8)
    top = knob_t + thread_l
    rod = threaded(0.0, knob_t - 1.0, top + 1.0)              # starts 1 inside the knob and overruns the tip: no shared face
    r_env, z_cone = R_MAJ + 0.5, top - TIP - 0.5              # an envelope 0.5 past the crest, then 45 degrees in to 5.5 at the tip
    lead = cyl(2 * r_env, knob_t - 2.0, z_cone + 0.01).union(
        cq.Workplane('XY').add(cq.Solid.makeCone(r_env, r_env - (top - z_cone), top - z_cone, cq.Vector(0, 0, z_cone))))
    return knob.union(rod.intersect(lead))


def nut(c, notches):
    """one square nut, as one cell of the bar: 25 x 25 x 10, its hole upright, `notches` on its -y edge"""
    B = rect(-NUT_W / 2, NUT_W / 2, -NUT_W / 2, NUT_W / 2, 0, NUT_T).edges('|Z').fillet(3.0).cut(nut_tool(c))
    for k in range(notches):
        xn = (k - (notches - 1) / 2) * 3.0
        B = B.cut(rect(xn - 0.75, xn + 0.75, -NUT_W / 2 - 1, -NUT_W / 2 + NOTCH, -1, NUT_T + 1))
    return B


def nut_tool(c, z0=-1.0, z1=NUT_T + 1.0):
    """what each nut hole cuts: the screw grown by c, overrunning both faces, with a 45 degree mouth at each face"""
    t = threaded(c, z0, z1)
    r = R_MAJ + c + MOUTH
    for zf, up in ((0.0, True), (NUT_T, False)):
        h = r - (R_MIN + c) + 1.0                             # down to inside the core, plus an overrun past the face
        if up:
            cone = cq.Solid.makeCone(r + 1.0, R_MIN + c - 0.01, h, cq.Vector(0, 0, zf - 1.0))
        else:
            cone = cq.Solid.makeCone(R_MIN + c - 0.01, r + 1.0, h, cq.Vector(0, 0, zf + 1.0 - h))
        t = t.union(cq.Workplane('XY').add(cone))
    return t


def nut_centres():
    return [(i * NUT_PITCH, 0.0) for i in range(len(CLEAR))]


def nuts(clear=CLEAR, centres=None):
    """the bar of three nuts as it prints, holes upright; notches on the -y edge say which is which"""
    centres = nut_centres() if centres is None else centres
    x0, x1 = -NUT_W / 2, centres[-1][0] + NUT_W / 2
    B = rect(x0, x1, -NUT_W / 2, NUT_W / 2, 0, NUT_T).edges('|Z').fillet(3.0)
    for (x, y), c, n in zip(centres, clear, range(1, len(clear) + 1)):
        B = B.cut(nut_tool(c).translate((x, y, 0)))
        for k in range(n):                                    # one to three notches, centred under the hole
            xn = x + (k - (n - 1) / 2) * 3.0
            B = B.cut(rect(xn - 0.75, xn + 0.75, -NUT_W / 2 - 1, -NUT_W / 2 + NOTCH, -1, NUT_T + 1))
    return B


def holes(clear=CLEAR, centres=None):
    centres = nut_centres() if centres is None else centres
    return [(x, y, 2 * (R_MAJ + c) + 0.1, 0.0, NUT_T) for (x, y), c in zip(centres, clear)]


GRID = np.linspace(-np.pi, np.pi, 3600, endpoint=False)    # a tenth of a degree


def polar(W, z, centre=(0.0, 0.0), hole=False):
    """a horizontal slice of the built solid at z, as its radius about `centre` at each angle of GRID: the outline (a screw) or the
    first hole in it (a nut). Both are star-shaped about the axis, so one radius an angle says it all"""
    f = cq.Workplane("XY").add(W.val()).section(z).faces().vals()   # at absolute z (section() is relative to its workplane)
    f = min(f, key=lambda q: (q.Center().x - centre[0]) ** 2 + (q.Center().y - centre[1]) ** 2)
    w = min(f.innerWires(), key=lambda q: (q.Center().x - centre[0]) ** 2 + (q.Center().y - centre[1]) ** 2) if hole else f.outerWire()
    pts = []
    for e in w.Edges():
        for t in np.linspace(0, 1, 40, endpoint=False):
            q = e.positionAt(t)
            pts.append((q.x - centre[0], q.y - centre[1]))
    a = np.array(pts)
    th, r = np.arctan2(a[:, 1], a[:, 0]), np.hypot(a[:, 0], a[:, 1])
    o = np.argsort(th)
    th, r = th[o], r[o]
    return np.interp(GRID, np.concatenate([th - 2 * np.pi, th, th + 2 * np.pi]), np.concatenate([r, r, r]))


def ideal(z, grow=0.0):
    """the drawing: radius() at each angle of GRID, at height z"""
    return np.array([radius(P * th / (2 * math.pi) - z) for th in GRID]) + grow


def check(quiet=False):
    """each check with its control. Returns the number failed. The fits are read off horizontal slices of the built solids: an exact
    overlap of two threads 0.2 apart ran past ten minutes (two near-parallel helical faces)"""
    bad = 0
    def ok(what, good, got=''):
        nonlocal bad
        bad += not good
        print(('PASS ' if good else 'FAIL ') + what + (': ' + got if got else ''))
    # the rod is whole: core and tooth. The first build's fuse kept the tooth alone, and its fit checks still passed
    L = 12.0
    S = threaded(0.0, -1.0, L - 1.0)
    v_rod, v_want = S.val().Volume(), rod_volume(0.0, L)
    ok('a threaded rod holds its core and tooth', abs(v_rod / v_want - 1) < 0.01 and S.val().isInside(cq.Vector(0, 0, 4.0)),
       '%.0f mm3, %.0f by hand' % (v_rod, v_want))
    lost = S.cut(cyl(2 * (R_MIN - 0.3), -5, L + 5))
    ok('control: the rod with its core gone reads short', abs(lost.val().Volume() / v_want - 1) > 0.5, '%.0f mm3' % lost.val().Volume())
    # the screw as it prints: its thread is the drawing's at every height along the shank, in phase
    s = screw()
    zs = [KNOB_T + 2.0, KNOB_T + 9.4, KNOB_T + 17.7]
    dev = max(np.abs(polar(s, z) - ideal(z)).max() for z in zs)
    ok("the printed screw's thread is the drawing's, in phase, at z %s" % ', '.join('%.1f' % z for z in zs), dev < 0.01, 'off by %.4f' % dev)
    turned = s.rotate((0, 0, 0), (0, 0, 1), 60.0)                # a sixth of a turn: the thread half a millimetre up
    dev_t = max(np.abs(polar(turned, z) - ideal(z)).max() for z in zs)
    ok('control: the same screw turned 60 degrees reads out of phase', dev_t > 0.3, 'off by %.2f' % dev_t)
    bb = s.val().BoundingBox()
    ok('the screw stands %.0f tall: knob %.0f + thread %.0f' % (KNOB_T + THREAD_L, KNOB_T, THREAD_L),
       abs(bb.zmax - (KNOB_T + THREAD_L)) < 0.05, 'zmax %.2f' % bb.zmax)
    # each nut: its hole is the drawing grown by c; the printed screw, at a height a whole number of turns up, clears it by c all round
    B = nuts()
    for i, ((x, y), c) in enumerate(zip(nut_centres(), CLEAR)):
        ok('nut %.2f: its bore is open down the middle' % c, not B.val().isInside(cq.Vector(x, y, NUT_T / 2)))
        zn = [2.0, 5.0, 8.0]                                      # inside both mouths (0.6 + the 1.0 depth)
        hole = {z: polar(B, z, (x, y), hole=True) for z in zn}
        dev = max(np.abs(hole[z] - ideal(z, c)).max() for z in zn)
        ok("nut %.2f: its thread is the drawing's grown by %.2f, in phase" % (c, c), dev < 0.01, 'off by %.4f' % dev)
        gap = min((hole[z] - polar(s, z + 3 * P)).min() for z in zn)
        ok('nut %.2f: the printed screw clears it by %.2f all round (its flanks by %.3f, c x cos 45)' % (c, c, c * math.cos(math.pi / 4)),
           abs(gap - c) < 0.01, 'least gap %.4f' % gap)
        half = min((hole[z] - polar(s, z + 3 * P + P / 2)).min() for z in zn)
        ok("control: the screw half a pitch out of phase crosses the nut's thread", half < -0.5, 'least gap %.2f' % half)
        fat = min((hole[z] - ideal(z, c + 0.05)).min() for z in zn)
        ok('control: a screw 0.05 a side fatter than the clearance reads tight', fat < 0, 'least gap %.3f' % fat)
    # every hole keeps its wall, the mouth chamfer excepted (the ring starts 0.05 past the thread's root, off its arcs)
    hb = HW.walls(B, holes(), 'thread nuts: every hole', mouth=MOUTH, quiet=quiet)
    ok('every nut hole keeps its wall', not hb, '%d holes' % len(holes()))
    near = [(0.0, 0.0), (NUT_PITCH, 0.0), (2 * NUT_PITCH - 9.5, 0.0)]
    hb2 = HW.walls(nuts(centres=near), holes(centres=near), 'control', mouth=MOUTH, quiet=True)
    ok('control: the third hole moved 9.5 toward the second breaks a wall', bool(hb2))
    return bad


def main(argv):
    bad = check()
    if argv[1:2] == ['check']:
        return bad
    from export import write_stl, health
    out = os.path.join(config.TWIN_OUT, 'print-desk-clamp'); os.makedirs(out, exist_ok=True)
    for name, part in (('thread_screw', screw()), ('thread_nuts', nuts())):
        p = os.path.join(out, name + '.stl')
        write_stl(part.val().wrapped, p, lin=0.01, ang=0.2)            # 0.01/0.1 made 1.4 M triangles; 0.02 left 6 self-crossings in the nuts
        good, msg = health(p)
        print('mesh report %s:' % name, 'ok' if good else 'BAD', msg)
        bad += not good
    return bad


if __name__ == '__main__':
    sys.exit(main(sys.argv))
