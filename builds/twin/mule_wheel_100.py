"""The mule's 100 mm wheel: a PLA hub on the brass hex coupling, and a TPU tyre stretched onto it (2026-12-06).

Why: Zach picked 100 mm wheels (Mule Wheels page, 12-06: 21 under the floor, a step about 31, against the kit's 67.5) and "TPU tyres on
PLA". The cover's nose is now shaped round them. He asked for "pla attachment for the wheels ... you should have the numbers for the hex
insert off the arms", to queue for review and testing next week.

The drive is the hex arm's, tested: the coupling's hex (12 across the flats, 6 long, his caliper) in a pocket 0.15 a side (arm B held six
full-power stalls, 0.62-0.64 N m, no rounding), a 2.0 cap on the coupling's end, the kit's own screw through a 4.5 hole ("it did push it
in flat"). The hub is that arm made round: a boss 22 across round the pocket, a disc at the outer face, a rim.

Where it sits across: the kit wheel's inner face stays at y 82.25 (the cover's sides stop 4.25 inside it), and the cap lands on the
coupling's end, taken as 18 out from the bracket's outer face (69.75): both estimates (measure sheet A and B). If the end is nearer the
bracket, the whole wheel moves in by the same amount.

The tyre: TPU 95A, 100 across, 4.5 thick, stretched 1 mm on its diameter over a 92 seat, between two 1.5 lips, keyed by eight ribs on
the seat into grooves in the tyre. How the tyre holds is untested: this wheel is its test piece.

Frame: the wheel's axis on z, its outer face on z = 0 (the bed), the motor toward +z; the inner face at z = WIDTH. * = picked.

    python builds/twin/mule_wheel_100.py check     # checks with controls
    python builds/twin/mule_wheel_100.py           # checks, then out/print-mule-wheel/wheel100_hub.stl (PLA) and _tyre.stl (TPU)
    python builds/twin/mule_wheel_100.py view      # the 3D page
"""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import numpy as np
import cadquery as cq
import config
from peg_test import rect, cyl, vol
import hole_walls as HW
import torque_arm_hex as TA

# the tested drive, from the hex arm
HEX_AF, HEX_L, COLLAR_D = TA.HEX_AF, TA.HEX_L, TA.COLLAR_D   # his caliper 12-06
CLEAR = 0.15                   # the pocket over the hex, a side: arm B, six full-power stalls, "slid on clean", "no rounding" (12-06)
CAP = TA.CAP                   # 2.0: the kit's screw pulled the arm's cap flat on the coupling's end
SCREW_D, SCREW_HOLE = TA.SCREW_D, TA.SCREW_HOLE              # about 4; 4.5 passes it
POCKET = TA.POCKET             # 6.5: the hex's 6 and 0.5 over the collar, so the cap lands on the end first
BOSS_R = TA.HUB_R              # 11: the arm's hub round the pocket (3.9 of wall past the corners)

# the wheel
D = 100.0                      # his pick, 12-06
WIDTH = 27.0                   # the kit wheel's width (his caliper)
BRACKET_FACE = 69.75           # the bracket's outer face (mule_fit: HW)
INNER_Y = 82.25                # the wheel's inner face: the kit's (his "~14" from the gearbox face): the cover's band rests on it
COUPLING_END_Y = BRACKET_FACE + 27.0   # the coupling's end: his caliper 12-11, sheet A, the bracket's outer face to the brass's end face, wheel off
                                       # (drawn 18 on 12-06, from the coupling's length, before it was measured)
Z_END = WIDTH - (COUPLING_END_Y - INNER_Y)                   # 12.5: the coupling's end face in the wheel's frame (21.5 at the 12-06 guess)
HEAD_BORE = 12.0               # * the bore down to the cap from the outer face: room for the kit screw's head (an M4 pan, 7-8; 12 takes a flanged one) and a driver.
                               #   His sheet's C3 is open
DISC = 2.4                     # * the disc at the outer face (six walls of 0.4)
RIM_T = 2.4                    # * the rim's wall under the tyre
SEAT_R = 46.0                  # * the tyre's seat: a tyre 4 thick on it
LIP_H, LIP_W = 1.5, 1.5        # * the lips at both edges: the tyre can't walk off sideways in a spin
LEAD = 1.0                     # * the inner lip's top chamfered 1 at 45: the tyre's lead-in
RIBS, RIB_W, RIB_H = 8, 2.0, 0.8   # * keys on the seat: the tyre can't slip round under 0.63 N m
WINDOWS, WIN_D, WIN_R = 6, 16.0, 27.5   # * the disc's windows (looks, and grams)
STEP = 0.2                     # the cap's two bridging layers over the head bore (the thick floor's pockets, 12-06: printing, untested)

# the tyre
TYRE_STRETCH = 1.0             # * its bore 1 under the seat's diameter
GROOVE_W, GROOVE_D = RIB_W + 0.4, RIB_H + 0.2   # the grooves round the ribs: 0.2 a side and over the top
TREAD = 24                     # * shallow cross grooves round the tread (looks; grip on the floor isn't measured)

M_PLA, M_TPU = 1.24e-3, 1.21e-3   # g/mm3


def hexagon(af, z0, z1):
    return TA.hexagon(af, z0, z1)


def coupling(z_end=Z_END, grow=0.0):
    """the brass coupling in the wheel: its end face at z_end, the hex then the collar toward the motor (+z)"""
    return hexagon(HEX_AF + 2 * grow, z_end, z_end + HEX_L).union(cyl(COLLAR_D + 2 * grow, z_end + HEX_L, z_end + HEX_L + 12.0))


def screw(d=SCREW_D, head=7.0, head_h=2.0, length=5.0):
    """the kit's screw (his caliper 12-11, sheet C: 4 across, 5 under the head, a head 7 across and 2 tall): its head on the cap's
    outer side, 5 - 2 = 3 of thread into the coupling, as on the arm, which held six full-power stalls with this screw"""
    zc = Z_END - CAP
    return cyl(head, zc - head_h, zc).union(cyl(d, zc - 0.01, zc + length))


def lip_top():
    """the inner lip: a 45 degree ridge. Its underside so it prints without support, its top as the tyre's lead-in (it goes on from here)"""
    return (cq.Workplane('XY').add(cq.Solid.makeCone(SEAT_R, SEAT_R + LIP_H, LIP_H, cq.Vector(0, 0, WIDTH - 2 * LIP_W), cq.Vector(0, 0, 1)))
            .union(cq.Workplane('XY').add(cq.Solid.makeCone(SEAT_R + LIP_H, SEAT_R + LIP_H - LEAD, LEAD, cq.Vector(0, 0, WIDTH - LEAD), cq.Vector(0, 0, 1))))
            .union(cyl(2 * (SEAT_R + LIP_H), WIDTH - LIP_W - 0.01, WIDTH - LEAD + 0.01))
            .cut(cyl(2 * (SEAT_R - 1.0), WIDTH - 2 * LIP_W - 1, WIDTH + 1)))         # a ring on the rim, not a lid (a solid cone closed the cup, 12-06)


def hub(clear=CLEAR, head_bore=HEAD_BORE, windows=True, lid=False):
    R_in = SEAT_R - RIM_T
    H = cyl(2 * SEAT_R, 0, WIDTH).cut(cyl(2 * R_in, DISC, WIDTH + 1))                     # the rim and the disc, a cup open to the motor
    H = H.union(cyl(2 * (SEAT_R + LIP_H), 0, LIP_W)).union(lip_top())                    # the lips
    if lid:                                                                               # the control: the first draft's lip, a disc
        H = H.union(cyl(2 * (SEAT_R + LIP_H), WIDTH - LIP_W, WIDTH))
    for k in range(RIBS):                                                                 # the keys on the seat
        a = 360.0 * k / RIBS
        H = H.union(rect(SEAT_R - 0.5, SEAT_R + RIB_H, -RIB_W / 2, RIB_W / 2, LIP_W, WIDTH - 2 * LIP_W).rotate((0, 0, 0), (0, 0, 1), a))
    H = H.union(cyl(2 * BOSS_R, 0, Z_END + POCKET))                                      # the boss
    H = H.cut(hexagon(HEX_AF + 2 * clear, Z_END, Z_END + POCKET + 1))                     # the hex pocket, open toward the motor
    zc = Z_END - CAP
    H = H.cut(cyl(head_bore, -1, zc))                                                     # the head's bore from the outer face
    H = H.cut(cyl(SCREW_HOLE, zc - 0.01, Z_END + 0.01))                                   # the screw's hole through the cap
    # the cap is a ceiling over the bore as it prints: two bridging layers, a slot the hole's width, then the hole's square
    H = H.cut(rect(-head_bore / 2, head_bore / 2, -SCREW_HOLE / 2, SCREW_HOLE / 2, zc - 0.01, zc + STEP))
    H = H.cut(rect(-SCREW_HOLE / 2, SCREW_HOLE / 2, -SCREW_HOLE / 2, SCREW_HOLE / 2, zc + STEP - 0.01, zc + 2 * STEP))
    if windows:
        for k in range(WINDOWS):
            a = math.radians(360.0 * k / WINDOWS + 30.0)
            H = H.cut(cyl(WIN_D, -1, DISC + 1, WIN_R * math.cos(a), WIN_R * math.sin(a)))
    return H


def tyre(stretched=True, extra_w=0.0):
    """the TPU tyre. stretched: on the seat (its bore the seat's); else as printed, its bore TYRE_STRETCH under"""
    r_in = SEAT_R if stretched else SEAT_R - TYRE_STRETCH / 2
    z0, z1 = LIP_W + 0.1, WIDTH - LIP_W - 0.1 + extra_w
    T = cyl(D, z0, z1).cut(cyl(2 * r_in, z0 - 1, z1 + 1))
    T = T.cut(cq.Workplane('XY').add(cq.Solid.makeCone(r_in - 0.01, r_in + LIP_H + 0.1, LIP_H + 0.11,
                                                       cq.Vector(0, 0, z1 - LIP_H - 0.1), cq.Vector(0, 0, 1))))   # round the inner lip's chamfer
    for k in range(RIBS):
        a = 360.0 * k / RIBS
        T = T.cut(rect(r_in - 1, r_in + GROOVE_D, -GROOVE_W / 2, GROOVE_W / 2, z0 - 1, z1 + 1).rotate((0, 0, 0), (0, 0, 1), a))
    for k in range(TREAD):                                                                # shallow cross grooves on the tread
        a = 360.0 * k / TREAD
        T = T.cut(rect(D / 2 - 1.0, D / 2 + 1, -1.0, 1.0, z0 + 2.0, z1 - 2.0).rotate((0, 0, 0), (0, 0, 1), a))
    return T


def place(W_, x, side=1, axle_z=22.6):
    """the wheel's frame onto the mule's: its axis along y, the inner face at y INNER_Y on that side"""
    P = W_.rotate((0, 0, 0), (1, 0, 0), 90).translate((x, INNER_Y + WIDTH, axle_z))
    return P if side > 0 else P.mirror('XZ')


def check():
    bad = 0
    def ok(what, good, got=''):
        nonlocal bad
        bad += not good
        print(('PASS ' if good else 'FAIL ') + what + (': ' + got if got else ''), flush=True)
    H = hub()
    ok('the hub is one valid solid', len(H.solids().vals()) == 1 and H.val().isValid())
    ring = cyl(2 * (SEAT_R - RIM_T - 0.3), DISC + 0.5, WIDTH + 0.5).cut(cyl(2 * (BOSS_R + 0.3), 0, WIDTH + 1))
    ok('the cup is open to the motor side: nothing between the boss and the rim above the disc', vol(H, ring) < 0.01, '%.2f mm3' % vol(H, ring))
    ok('control: the first draft (its lip a solid disc) reads closed', vol(hub(lid=True), ring) > 100.0)
    v = vol(H, coupling())
    ok('the coupling sits in the pocket (0.15 a side, the tested arm B), its end on the cap', v < 0.01, '%.3f mm3' % v)
    ok('control: a hex 0.16 bigger a side reads tight', vol(H, coupling(grow=CLEAR + 0.01)) > 0.001)
    ok('control: the coupling 0.2 further in hits the cap', vol(H, coupling(z_end=Z_END - 0.2)) > 0.001)
    ok('the screw passes the cap', vol(H, screw()) < 0.01)
    ok('control: a 4.6 screw reads tight', vol(H, screw(SCREW_HOLE + 0.1)) > 0.001)
    ok('the cap is the arm\'s: 2.0 (3 of the screw\'s 5 left in the thread, as on the arm)', abs(CAP - 2.0) < 1e-9)
    corner = (HEX_AF + 2 * CLEAR) / math.sqrt(3)
    ok('the boss keeps 3 of wall past the pocket\'s corners', BOSS_R - corner >= 3.0, '%.2f' % (BOSS_R - corner))
    hw = HW.walls(H, [(0, 0, SCREW_HOLE, Z_END - CAP + 2 * STEP, Z_END)] +
                  [(WIN_R * math.cos(math.radians(60 * k + 30)), WIN_R * math.sin(math.radians(60 * k + 30)), WIN_D, 0, DISC) for k in range(WINDOWS)],
                  'wheel hub', mouth=0.0, quiet=True, wall=HW.WALL_LOAD)   # 2 mm: the hub takes the motor's stall torque (12-11)
    ok('every hole keeps 2 mm of wall, a loaded part (the screw\'s, the six windows)', not hw, str(hw))
    hw0 = HW.walls(hub(), [(WIN_R, 0, WIN_D + 22.0, 0, DISC)], 'control', mouth=0.0, quiet=True)
    ok('control: a window 38 across breaks its wall', bool(hw0))
    T = tyre()
    v = vol(H, T)
    g = 0.0
    ok('the tyre, stretched on, sits on the seat between the lips, its grooves over the ribs: touching, not cutting', v < 0.01, '%.3f mm3' % v)
    ok('control: a tyre 0.5 wider hits the inner lip', vol(H, tyre(extra_w=0.5)) > 0.01)
    ok('control: the tyre as printed (its bore 1 under) grips the seat', vol(H, tyre(stretched=False)) > 1.0)
    bb = T.val().BoundingBox()
    ok('the wheel is 100 across and 27 wide', abs(bb.xlen - D) < 0.05 and abs(H.val().BoundingBox().zlen - max(WIDTH, Z_END + POCKET)) < 0.05,  # the boss may end inside the rim (12-11: it does, at A 27)
       '%.2f across; the hub %.1f long (the boss ends %.1f %s the inner face, inside r %g)' % (bb.xlen, H.val().BoundingBox().zlen, abs(Z_END + POCKET - WIDTH), 'past' if Z_END + POCKET > WIDTH else 'inside', BOSS_R))
    # on the mule: four wheels, against the cover, the brackets' heads and the floor
    import mule_cover as C, mule_body as MB, mule_fit as MU
    o, corners = MU.drive('B')
    Wh = None
    for c in corners:
        w = place(H.union(T), c['x'], c['s'], o['axle'])
        Wh = w if Wh is None else Wh.union(w)
    S = C.shell()
    v = vol(S, Wh); g = MB.gap(S, Wh) if v < 0.01 else 0.0
    ok('the cover clears the four wheels by 3 or more (the boss is nearest)', v < 0.01 and g >= 3.0, 'gap %.2f' % g)
    M = MB.mule()
    for k in ('brackets', 'heads', 'motors', 'floor', 'shelf'):
        v = vol(M[k], Wh); g = MB.gap(M[k], Wh) if v < 0.01 else 0.0
        ok('the wheels clear the %s by 2 or more' % k, v < 0.01 and g >= 2.0, 'gap %.2f' % g)
    v0 = vol(S, place(H.union(T), corners[0]['x'], corners[0]['s'], o['axle']).translate((0, -corners[0]['s'] * 8.0, 0)))
    ok('control: a wheel 8 further in hits the cover', v0 > 0.01)
    mass = (H.val().Volume() * M_PLA, T.val().Volume() * M_TPU)
    ok('weights solid: hub %.0f g PLA, tyre %.0f g TPU, %.0f a wheel (the kit wheel 76.5)' % (mass[0], mass[1], sum(mass)), True)
    return bad


def export():
    from export import write_stl, health
    out = os.path.join(config.TWIN_OUT, 'print-mule-wheel'); os.makedirs(out, exist_ok=True)
    bad = 0
    for name, W_ in (('wheel100_hub', hub()), ('wheel100_tyre', tyre(stretched=False))):   # as they lie: outer face, and a tyre edge, on the bed
        p = os.path.join(out, name + '.stl')
        bb = W_.val().BoundingBox()
        write_stl(W_.translate((0, 0, -bb.zmin)).val().wrapped, p, lin=0.02, ang=0.2)
        good, msg = health(p)
        print('mesh report %s:' % name, 'ok' if good else 'BAD', msg)
        bad += not good
    return bad


def view():
    """the page: the wheel on the mule's front-left corner beside the kit wheel, the coupling, the cover's side; and the wheel alone, cut"""
    import base64
    import mule_body as MB, mule_fit as MU, mule_cover as C, mule_floor_thick as MFT
    def mesh(W_, tol=0.08):
        return MB.mesh(W_, tol)
    o, corners = MU.drive('B')
    c = [q for q in corners if q['s'] < 0 and q['x'] > 100][0]           # the front-left wheel: the -y side, the Pi end
    H, T = hub(), tyre()
    cut = rect(-60, 60, 0, 60, -5, 40)
    parts = dict(
        hub=(mesh(place(H, c['x'], c['s'], o['axle'])), '#8d9399'),
        tyre=(mesh(place(T, c['x'], c['s'], o['axle'])), '#2e3236'),
        hub_cut=(mesh(place(H.cut(cut), c['x'], c['s'], o['axle'])), '#8d9399'),
        tyre_cut=(mesh(place(T.cut(cut), c['x'], c['s'], o['axle'])), '#2e3236'),
        coupling=(mesh(place(coupling(), c['x'], c['s'], o['axle'])), '#c9a23c'),
        screw=(mesh(place(screw(), c['x'], c['s'], o['axle'])), '#30343a'),
        kit=(mesh(MB.mule()['wheels'].intersect(rect(c['x'] - 40, c['x'] + 40, -120, -70, -20, 70))), '#5b6168'),
        brackets=(mesh(MB.mule()['brackets'].intersect(rect(c['x'] - 30, c['x'] + 30, -80, -40, -10, 60))), '#b8bec6'),
        motor=(mesh(MB.mule()['motors'].intersect(rect(c['x'] - 30, c['x'] + 30, -80, -10, -10, 60))), '#4a6a8f'),
        shell=(mesh(C.shell().intersect(rect(c['x'] - 60, c['x'] + 50, -80, -60, -10, 70)), 0.1), '#c8312b'),
        floor=(mesh(MFT.floor().intersect(rect(c['x'] - 60, c['x'] + 20, -80, -30, -20, 10))), '#7d838a'))
    meta = dict(centre=[c['x'], c['s'] * 95.0, o['axle']])
    tpl = open(os.path.join(HERE, 'mule_wheel_100_view_template.html'), encoding='utf-8').read()
    pub = os.path.join(config.TWIN_OUT, 'print-mule-wheel', 'view'); os.makedirs(pub, exist_ok=True)
    p = os.path.join(pub, 'index.html')
    open(p, 'w', encoding='utf-8').write(tpl.replace('/*DATA*/', 'window.PARTS=' + json.dumps(parts) + ';window.META=' + json.dumps(meta) + ';'))
    print('wrote', p)


def main(argv):
    if argv[1:2] == ['view']:
        view()
        return 0
    bad = check()
    if argv[1:2] == ['check']:
        return bad
    return bad + export()


if __name__ == '__main__':
    sys.exit(main(sys.argv))
