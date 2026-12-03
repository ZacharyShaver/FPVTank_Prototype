"""A desk clamp for the one-wheel bench: holds the mule floor's front end to Zach's desk (2026-12-01).

Zach, 2026-12-01: "design a nice clamp for me that fits the front part of the bench so i can clamp it to my desk". The screw: "big
screw actually" (a printed one, over an M3 x 20 and nut). His desk (sheet process/measure-sheets/2026-12-01-desk-clamp-sheet.png):
"A is 15mm B is zero the space under it is about half a foot tall": the top is 15 thick, nothing stands proud of its front face, and
the space under its front edge is open, about 150 tall (an estimate; nothing here needs more than about 70).

What the bench needs from it: the floor's front end stays put on the desk while a motor runs, reverses and stalls on the bench, and
while the torque arm is pulled on the luggage scale (0.22 N m at 12 V by the seller's table, about 3 N at the arm's 75 mm hole; the
sim's 1.0 N m would be 13 N); a bump from a hand doesn't shift it; it goes on and off in a minute, by hand, no tools. What would kill
it: the screw stripping or binding (a printed thread is untested on the K2: print_thread.py), the frame bending open at its corners,
the floor bending where the clamp presses it, the clamp hitting the motor or the brackets.

The shape, in the desk's frame (x into the desk from its front face, y along the edge, z up from the desk's top):
  frame   a C, 42 wide, printed on its side so no layer line crosses a corner: the top jaw lies on the floor's front strip between the
          front brackets (59.5 clear; 42 also stays off the motors' encoder boards at |y| 22.25), 8 tall so it stays under them; the
          spine runs down the desk's front face; the lower jaw sits under the top, a slot through it for the nut
  nut     the thread test's square nut, 25 x 25 x 10, dropped into the slot from the side; printed in all three clearances (one to
          three notches) so the clamp is its own thread test: use the one that turns smooth
  screw   comes up from under the desk: a 40 knob, 32 of thread, its flat tip on the desk's underside
  shim    the floor rests on the M3 nuts under it (its boxes and brackets), so its front strip, with nothing under it, would bend down
          when clamped. A loose plate under the strip fills that gap, two 5.0 pegs up into the front row's 5.1 holes (his tested peg
          fit, 11-08), so it also stops the floor sliding. The clamp squeezes floor, shim and desk together.
Frame: the desk's, above. The floor's own frame (x from its front edge, y across, z from its underside) sits in it at z = SHIM.
* = picked.

    python builds/twin/desk_clamp.py          # build, check, export out/print-desk-clamp/clamp_*.stl
    python builds/twin/desk_clamp.py check    # the checks only
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import numpy as np
import cadquery as cq
import config
from peg_test import rect, cyl, vol, FLOOR
import hole_walls as HW
import print_thread as PT

A = 15.0                      # the desk top's thickness: his word, 2026-12-01
SHIM = 2.4                    # * the gap under the floor's front edge: an M3 nut's 2.4 (DIN 934), to be his caliper
W = 42.0                      # * the clamp's width, y +-21
T_SPINE, T_TOP = 10.0, 8.0    # * the spine's thickness; the top jaw's (the motors' cans sit 10.5 over the floor)
X_TOP = 30.0                  # * how far the top jaw reaches over the floor
GAP = 8.0                     # * the lower jaw's top to the desk's underside: room to slide on, and for A to be 2 off either way
BOT_T, TOP_T = 5.0, 2.6       # * the lower jaw under and over the nut
SLOT_C = 0.2                  # * the nut's slot, a side (the tested slide is 0.15 at 21 mm; a drop-in by hand)
X_S = 16.0                    # * the screw's axis from the desk's front face
HOLE_D = 15.0                 # * the screw's pass through the jaw: 0.5 a side over the crest, a teardrop on the bed
KNOB_D, KNOB_T, THREAD_L = 40.0, 10.0, 32.0    # * the clamp's thumbscrew
SHIM_X = 30.0                 # * the shim's depth under the floor, the top jaw's reach
PEG_D, PEG_H = 5.0, 2.0       # the tested 5 mm peg in the floor's 5.1 hole ("slightly tight with a little snap", 11-08); 2 of the 2.6
PEGS = ((7.5, -7.5), (7.5, 7.5))    # the floor's front row (mule_floor: 7.5 from the front edge, 15 apart)

Z_U = SHIM + FLOOR                       # the top jaw's underside: on the floor's top
Z_TOP = Z_U + T_TOP
Z_JAW = -A - GAP                         # the lower jaw's top
Z_BOT = Z_JAW - (BOT_T + PT.NUT_T + 2 * SLOT_C + TOP_T)
Z_NUT = Z_BOT + BOT_T + SLOT_C           # the nut's underside, centred in its slot
X_LOW = X_S + PT.NUT_W / 2 + SLOT_C + 5.3


def teardrop(d, x, z0, z1, tip=+1):
    """a hole along z, its 45 degree roof toward +y (print up, once the frame lies on its side)"""
    r = d / 2
    k = r / math.sqrt(2)
    roof = (cq.Workplane('XY').workplane(offset=z0).polyline([(x - k, tip * k), (x, tip * r * math.sqrt(2)), (x + k, tip * k)]).close()
            .extrude(z1 - z0))
    return cyl(d, z0, z1, x, 0).union(roof)


def frame(width=W, hole_d=HOLE_D, slot_c=SLOT_C):
    """the C in the desk's frame"""
    pts = [(-T_SPINE, Z_BOT), (X_LOW, Z_BOT), (X_LOW, Z_JAW), (0, Z_JAW), (0, Z_U), (X_TOP, Z_U), (X_TOP, Z_TOP), (-T_SPINE, Z_TOP)]
    F = cq.Workplane('XZ').polyline(pts).close().extrude(width / 2, both=True)
    for x, z, r in ((-T_SPINE, Z_TOP, 6.0), (-T_SPINE, Z_BOT, 6.0), (X_LOW, Z_BOT, 3.0), (X_LOW, Z_JAW, 2.0), (X_TOP, Z_TOP, 3.0),
                    (X_TOP, Z_U, 1.0), (0, Z_JAW, 4.0)):
        F = F.edges('|Y').edges(cq.selectors.NearestToPointSelector((x, 0, z))).fillet(r)
    hw = PT.NUT_W / 2 + slot_c
    F = F.cut(rect(X_S - hw, X_S + hw, -width / 2 - 1, width / 2 + 1, Z_NUT - slot_c, Z_NUT + PT.NUT_T + slot_c))
    return F.cut(teardrop(hole_d, X_S, Z_BOT - 1, Z_JAW + 1))


def shim(pegs=PEGS):
    """the plate under the floor's front strip, flat on the desk; its pegs go up into the floor's holes"""
    S = rect(0, SHIM_X, -W / 2, W / 2, 0, SHIM).edges('|Z').fillet(2.0)
    for x, y in pegs:
        S = S.union(cyl(PEG_D, SHIM - 0.2, SHIM + PEG_H, x, y).faces('>Z').edges().chamfer(0.4))
    return S


def screw_at(tip_z, nut_z=Z_NUT):
    """the clamp's thumbscrew with its tip at tip_z, turned so its thread meets the nut's (a screw turns as it climbs)"""
    s = PT.screw(KNOB_D, KNOB_T, THREAD_L, scallops=12)
    dz = tip_z - (KNOB_T + THREAD_L)
    turn = 360.0 * (dz - nut_z) / PT.P
    return s.rotate((0, 0, 0), (0, 0, 1), turn).translate((X_S, 0, dz))


def nut_at(c, n=1):
    return PT.nut(c, n).translate((X_S, 0, Z_NUT))


def floor_here():
    """the mule floor as printed (mule_floor.py), on the shim"""
    import mule_floor as MF
    return MF.floor().translate((0, 0, SHIM))


def motors_here():
    """the two front motors and their steel brackets in the mule fit (only the right one is fitted on the bench; the left comes Saturday)"""
    import mule_fit as MU
    _, corners = MU.drive('B')
    out = []
    for c in corners:
        if abs(c['x'] - MU.AX[0]) < 0.01:
            for s in c['motor'] + c['bracket']:
                out.append(cq.Workplane('XY').add(s).translate((0, 0, SHIM)))
    return out


def desk():
    return rect(0, 300, -150, 150, -A, 0)


def to_print(part, kind):
    """print orientation: the frame on its side (its profile on the bed, the width up); the rest as drawn, on the bed"""
    if kind == 'frame':
        part = part.rotate((0, 0, 0), (1, 0, 0), 90)
    bb = part.val().BoundingBox()
    return part.translate((-bb.xmin, -bb.ymin, -bb.zmin))


def check(quiet=False):
    """each check with its control. Returns the number failed"""
    bad = 0
    def ok(what, good, got=''):
        nonlocal bad
        bad += not good
        print(('PASS ' if good else 'FAIL ') + what + (': ' + got if got else ''))
    F, S, D = frame(), shim(), desk()
    FL = floor_here()
    M = motors_here()
    # where it sits: the stack is desk, shim, floor; the top jaw on the floor, the lower jaw GAP under the desk
    ok('the frame clears the floor, the shim and the desk', max(vol(F, FL), vol(F, S), vol(F, D)) < 0.001)
    ok('the top jaw sits on the floor\'s top', F.val().distance(FL.val()) < 0.01, 'gap %.3f' % F.val().distance(FL.val()))
    under = lambda d: vol(F, rect(5.0, 300, -150, 150, -A - d, -A))    # the room under the desk, past the inner corner's 4 fillet
    ok('the lower jaw\'s top sits %.0f under the desk' % GAP, under(GAP - 0.05) < 0.001, 'jaw top at %.1f' % Z_JAW)
    ok('control: a desk %.1f thick runs into the lower jaw' % (A + GAP + 0.5), under(GAP + 0.5) > 1.0)
    # the shim: its pegs in the floor's front holes, nothing else touching
    v = vol(S, FL)
    ok('the shim\'s pegs go into the floor\'s front holes', v < 0.001, '%.4f mm3' % v)
    v2 = vol(shim(pegs=((15.0, -7.5), (15.0, 7.5))), FL)
    ok('control: pegs 7.5 back, between the rows, hit the floor', v2 > 1.0, '%.1f mm3' % v2)
    ok('the shim sits on the desk and under the floor', S.val().distance(D.val()) < 0.01 and S.val().distance(FL.val()) < 0.01)
    # the motors and brackets (both front corners)
    vm = max(vol(F, m) for m in M)
    gm = min(F.val().distance(m.val()) for m in M)
    ok('the frame clears both front motors and their brackets', vm < 0.001 and gm > 1.0, 'least gap %.2f' % gm)
    wide = frame(width=W + 20)
    ok('control: a frame 62 wide, past the 59.5 between the brackets, hits them', max(vol(wide, m) for m in M) > 0.01)
    up = F.translate((0, 0, 3.0)).union(frame(width=48).translate((0, 0, 3.0)))
    ok('control: 48 wide and 3 higher, its top jaw hits an encoder board', max(vol(up, m) for m in M) > 0.01)
    ok('the shim clears the brackets', max(vol(S, m) for m in M) < 0.001, 'least gap %.2f' % min(S.val().distance(m.val()) for m in M))
    # the frame slides on from the front at its working height, the screw backed off (tip 1 under the jaw's top)
    hit = []
    for dx in (-80, -60, -40, -30, -20, -10, -5, -1):
        Fm = F.translate((dx, 0, 0))
        hit += [dx for o in (FL, S, D) + tuple(M) if vol(Fm, o) > 0.001]
    ok('the frame slides on from the front, nothing in its way', not hit, str(sorted(set(hit))))
    low = F.translate((-20, 0, -3.0))
    ok('control: slid on 3 lower, its top jaw runs into the floor\'s edge', vol(low, FL) > 0.01)
    # the screw: tight on the desk's underside it passes the jaw and the nut, its knob below the jaw
    sc = screw_at(-A)
    ok('the screw, tight, passes the jaw', vol(sc, F) < 0.001)
    ok('the screw\'s tip meets the desk\'s underside', sc.val().distance(D.val()) < 0.01 and vol(sc, D) < 0.001)
    knob_gap = Z_BOT - (-A - THREAD_L)
    ok('its knob clears the jaw by %.1f when tight' % knob_gap, knob_gap >= 3.0)
    ok('backed off to 1 under the jaw\'s top, the tip is still in the whole nut', Z_JAW - 1 - (Z_NUT + PT.NUT_T) > 0)
    tight = frame(hole_d=13.5)
    ok('control: a 13.5 pass hits the screw', vol(sc, tight) > 0.01)
    # the screw in each nut: the thread test's slice check, in the clamp
    for c, n in zip(PT.CLEAR, (1, 2, 3)):
        N = nut_at(c, n)
        zs = [Z_NUT + 2.0, Z_NUT + 5.0, Z_NUT + 8.0]
        gap = min((PT.polar(N, z, (X_S, 0), hole=True) - PT.polar(sc, z, (X_S, 0))).min() for z in zs)
        ok('nut %.2f (%d notch%s): the clamp\'s screw clears it by %.2f all round' % (c, n, 'es' if n > 1 else '', c), abs(gap - c) < 0.01,
           'least gap %.4f' % gap)
        ok('nut %.2f sits in its slot' % c, vol(N, F) < 0.001)
    sc_wrong = screw_at(-A - PT.P / 2).translate((0, 0, PT.P / 2))       # turned half a turn without climbing
    gw = min((PT.polar(nut_at(0.2), z, (X_S, 0), hole=True) - PT.polar(sc_wrong, z, (X_S, 0))).min() for z in (Z_NUT + 2.0, Z_NUT + 5.0))
    ok('control: the screw half a turn out of phase crosses the nut\'s thread', gw < -0.5, 'least gap %.2f' % gw)
    # the nut drops into its slot from the side
    path = [y for y in (-45, -35, -25, -15, -5, 0) if vol(nut_at(0.3).translate((0, y, 0)), F) > 0.001]
    ok('the nut slides into its slot from the side', not path, str(path))
    fat = PT.nut(0.3, 2).translate((X_S, 0, Z_NUT)).union(rect(X_S - PT.NUT_W / 2 - 0.3, X_S + PT.NUT_W / 2 + 0.3, -3, 3, Z_NUT, Z_NUT + 1))
    ok('control: a nut 0.3 a side wider jams in the slot', vol(fat, F) > 0.01)
    # every hole keeps its wall: the screw's pass through the jaw, over and under the nut (its teardrop's reach), and each nut's hole
    reach = HOLE_D * math.sqrt(2)
    hb = HW.walls(F, [(X_S, 0, reach, Z_BOT, Z_NUT - SLOT_C), (X_S, 0, reach, Z_NUT + PT.NUT_T + SLOT_C, Z_JAW)], 'clamp frame: the screw\'s pass',
                  mouth=0.0, quiet=quiet)
    ok('the screw\'s pass keeps its wall in the jaw', not hb)
    hb2 = HW.walls(frame(hole_d=HOLE_D + 12), [(X_S, 0, (HOLE_D + 12) * math.sqrt(2), Z_BOT, Z_NUT - SLOT_C)], 'control', mouth=0.0, quiet=True)
    ok('control: a 27 pass breaks the jaw\'s wall', bool(hb2))
    for c, n in zip(PT.CLEAR, (1, 2, 3)):
        hn = HW.walls(PT.nut(c, n), [(0, 0, 2 * (PT.R_MAJ + c) + 0.1, 0, PT.NUT_T)], 'nut %.2f' % c, mouth=PT.MOUTH, quiet=True)
        ok('nut %.2f keeps its wall, notches and all' % c, not hn)
    return bad


def parts():
    """(name, part as it prints)"""
    out = [('clamp_frame', to_print(frame(), 'frame')), ('clamp_shim', to_print(shim(), 'shim')),
           ('clamp_screw', to_print(PT.screw(KNOB_D, KNOB_T, THREAD_L, scallops=12), 'screw'))]
    for c, n in zip(PT.CLEAR, (1, 2, 3)):
        out.append(('clamp_nut_%d' % n, to_print(PT.nut(c, n), 'nut')))
    return out


def mesh(part, tol):
    """(positions, indices) as base64 little-endian float32 / uint32, for the view"""
    import base64
    vs, ts = part.val().tessellate(tol, 0.4)
    p = np.array([(v.x, v.y, v.z) for v in vs], '<f4').ravel()
    i = np.array(ts, '<u4').ravel()
    return base64.b64encode(p.tobytes()).decode(), base64.b64encode(i.tobytes()).decode()


def view():
    """out/print-desk-clamp/desk_clamp_view.html: the clamp tight on his bench and desk, with the steps that put it on"""
    import json
    n0, PT.SECTION_N = PT.SECTION_N, 72              # the view's thread at 5 degree steps (the printed one is at 1): 10 MB down to about 1
    try:
        threads = {'nut': (nut_at(0.30, 2), 0.1), 'screw': (screw_at(-A), 0.1)}
    finally:
        PT.SECTION_N = n0
    parts = {
        'frame': (frame(), 0.05), 'shim': (shim(), 0.05), **threads,
        'floor': (floor_here().intersect(rect(0, 95, -75, 75, -5, 20)), 0.05),
        'desk': (rect(0, 160, -110, 110, -A, 0), 0.5),
        'drawer': (rect(0, 160, -110, 110, -A - 175, -A - 150), 0.5),
    }
    for k, m in enumerate(motors_here()):
        parts['motor%d' % k] = (m, 0.1)
    data = {k: mesh(p, t) for k, (p, t) in parts.items()}
    meta = dict(A=A, SHIM=SHIM, X_S=X_S, P=PT.P, Z_NUT=Z_NUT, Z_JAW=Z_JAW, THREAD_L=THREAD_L, KNOB_T=KNOB_T)
    tpl = open(os.path.join(HERE, 'desk_clamp_view_template.html'), encoding='utf-8').read()
    out = os.path.join(config.TWIN_OUT, 'print-desk-clamp'); os.makedirs(out, exist_ok=True)
    html = tpl.replace('/*DATA*/', 'window.MESH=' + json.dumps(data) + ';window.META=' + json.dumps(meta) + ';')
    p = os.path.join(out, 'desk_clamp_view.html')                   # one file, to open locally
    open(p, 'w', encoding='utf-8').write(html)
    pub = os.path.join(out, 'view'); os.makedirs(pub, exist_ok=True)  # to publish: the page, its meshes beside it
    open(os.path.join(pub, 'index.html'), 'w', encoding='utf-8').write(tpl.replace('/*DATA*/', 'window.META=' + json.dumps(meta) + ';'))
    json.dump(data, open(os.path.join(pub, 'desk_clamp_mesh.json'), 'w'))
    print('wrote %s (%.1f MB) and %s' % (p, len(html) / 1e6, pub))
    return 0


def main(argv):
    if argv[1:2] == ['view']:
        return view()
    bad = check()
    if argv[1:2] == ['check']:
        return bad
    from export import write_stl, health
    out = os.path.join(config.TWIN_OUT, 'print-desk-clamp'); os.makedirs(out, exist_ok=True)
    for name, part in parts():
        p = os.path.join(out, name + '.stl')
        write_stl(part.val().wrapped, p, lin=0.01, ang=0.2)
        good, msg = health(p)
        print('mesh report %s:' % name, 'ok' if good else 'BAD', msg)
        bad += not good
    return bad


if __name__ == '__main__':
    sys.exit(main(sys.argv))
