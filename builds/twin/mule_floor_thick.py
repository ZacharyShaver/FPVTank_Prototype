"""The mule's thick floor: the floor and the belly in one piece, stiff enough not to sag (2026-12-06).

Zach, 2026-12-06: "the plate sags, it bends inwards a bit and kinda folds slightly we need a better bottom for this thing". Then, given a
thick floor or ribs under the old one: "Thick floor".

Why it sags: the 2.6 plate spans the 210 between the axles with about 1 kg on it (2,100 g less the motors, brackets and wheels over the
supports), and its 5.1 holes every 15 take a third out of every row across, so each row is a hinge. A beam estimate gives 3.6 mm in the
middle at E 2500, more as PLA creeps. Stiffness goes with the cube of the thickness.

The requirement. What the robot needs from its bottom: carry the brackets square and every box and the shelf where they are now, without a
visible sag (a target: under 0.5 mm in the middle by the estimate); a flat underside with nothing proud to drag (the belly's job); the
cover's shell sits on it and screws to it, as it did to the belly; ground clearance no worse than the belly's 5.15. What would kill it: a
screw that no longer reaches its nut, a box or the shelf that no longer fits its holes, a crack from a bracket hole in a drop, a nut
that spins in its pocket, the plate lifting at the corners on the bed. The bench test: on the mule with every box on, a straight edge
along the floor between the axles reads the sag (the old plate's against it), then the gauge drops (15 and 30 cm).

The shape. The floor as it was (mule_floor: its top at z 2.6, every hole where it was, so every box, bracket and the shelf drop on as
before) grown down to z -6, the belly's bottom, so it is 8.6 thick: printed with skins and infill it is a sandwich, about 36 times as
stiff. Its outline is the belly's: 250 long, +-75.7 across at full height (0.3 inside the shell's wall), a 2 ledge out to +-78 that the
shell's rim stands on (z -4, as on the belly), the belly's rounded corners and ramped bottom edge, and the belly's two lips each side for
the shell's side screws. Under every hole a hex pocket opens downward, 6 deep, so the plate above it is today's 2.6: a nut sits in it for
a screw from above (the brackets' M3 x 8 as now, its end 1.5 past the nut and still inside), or a button head for a screw from below
(the shelf's M3 x 12, as now). So every screw length on the mule today still works, and nothing hangs under the floor. No heat-set
inserts: his insert plate failed them (11-22, "nut was better").

Prints bottom down: each pocket's roof is bridged in two steps (a slot the hole's width, then a square), so no ring of the hole hangs.
Frame: the mule fit's (x along, y across, z up from the old floor's underside; the ground at z -11.15). * = picked.

    python builds/twin/mule_floor_thick.py check    # the checks, each with its control
    python builds/twin/mule_floor_thick.py          # checks, then export out/print-mule/mule_floor_thick.stl
    python builds/twin/mule_floor_thick.py view     # the 3D page, before and after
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
import mule_fit as MU
import mule_floor as MFL
import mule_cover as C
import mule_body as MB
import pi_shelf as PS

Z_BOT = -C.NUT_DROP - C.T_BELLY          # -6: the belly's bottom, so the ground clearance stays 5.15
Z_TOP = FLOOR                            # 2.6: the top doesn't move
ROOF = FLOOR                             # * the plate over each pocket: today's 2.6, so today's screw lengths all work
Z_POCKET = Z_TOP - ROOF                  # 0: the pockets' tops
HEX_AF = 5.9                             # * an M3 nut's 5.5 flats + 0.2 a side (the belly's slot); its 6.35 corners can't turn in it
HEX_AC = HEX_AF / math.cos(math.radians(30))
STEP = 0.2                               # * the two bridging layers over each pocket (his 0.20 layers)
Y_BODY = C.LIP_Y[1]                      # 75.7: full height out to 0.3 inside the shell's wall (76)
Y_LEDGE = C.Y_SIDE                       # 78: the ledge the shell's rim stands on
Z_LEDGE = -C.NUT_DROP                    # -4: its top, where the belly's was
R_PLAN = C.R_PLATE                       # 8: the belly's corners
RAMP = 1.5                               # the belly's bottom-edge chamfer
E_PLA = 2500.0                           # * MPa, printed PLA: a guess for the sag estimate only
W_SPAN = (2100.0 - 4 * (MU.M_MOTOR + MU.M_BRACKET + 40.0)) * 9.81 / 1000   # N between the axles: his 2,100 g less the ends (40 g a wheel *)


def holes():
    """(x, y, d, kind) of every hole through the floor: the lattice (5.1), the shelf's feet (3.5), the brackets (4.0)"""
    feet = [(a, b) for a, b in PS.FEET]
    out = [(x, y, MFL.FOOT_HOLE if any(abs(x - a) < 0.01 and abs(y - b) < 0.01 for a, b in feet) else MFL.HOLE,
            'foot' if any(abs(x - a) < 0.01 and abs(y - b) < 0.01 for a, b in feet) else 'lattice') for x, y in MFL.lattice_holes()]
    return out + [(x, y, MFL.BR_HOLE, 'bracket') for x, y in MFL.bracket_holes()]


def pocket(x, y, d, af=HEX_AF, roof=ROOF):
    """the hex pocket under a hole, open at the bottom, with its two bridging steps: a slot the hole's width, then a square"""
    zp = Z_TOP - roof
    P = cq.Workplane('XY').workplane(offset=Z_BOT - 1).center(x, y).polygon(6, af / math.cos(math.radians(30))).extrude(zp - Z_BOT + 1)
    P = P.union(rect(x - af / math.cos(math.radians(30)) / 2, x + af / math.cos(math.radians(30)) / 2, y - d / 2, y + d / 2, zp - 0.01, zp + STEP))
    return P.union(rect(x - d / 2, x + d / 2, y - d / 2, y + d / 2, zp + STEP - 0.01, zp + 2 * STEP))


def body():
    """the slab, before any hole: full height to +-75.7, the ledge to +-78, rounded, the bottom edge ramped"""
    B = rect(0, MFL.L_X, -Y_LEDGE, Y_LEDGE, Z_BOT, Z_TOP).edges('|Z').fillet(R_PLAN).faces('<Z').edges().chamfer(RAMP)
    for sg in (1, -1):                                   # one slab, the step cut out: two bodies unioned on their shared end faces
        B = B.cut(rect(-10, MFL.L_X + 10, *sorted((sg * Y_BODY, sg * 100)), Z_LEDGE, Z_TOP + 1))   # meshed with open seams (12-06)
    return B


def lips():
    """the belly's lips for the shell's side screws, standing on the floor's edge band: a nut slot each, the side screw's hole"""
    B = None
    for x in C.LIPS:
        for sg in (1, -1):
            l = rect(x - C.LIP_W / 2, x + C.LIP_W / 2, *sorted((sg * C.LIP_Y[0], sg * C.LIP_Y[1])), Z_TOP - 0.5, C.LIP_TOP).edges('|Y').fillet(3.0)
            B = l if B is None else B.union(l)
    return B


def floor(af=HEX_AF, roof=ROOF, with_pockets=True):
    F = body().union(lips())
    for x, y, d, _ in holes():
        F = F.cut(cyl(d, Z_BOT - 1, Z_TOP + 1, x, y))
        if with_pockets:
            F = F.cut(pocket(x, y, d, af, roof))
    for x in C.LIPS:
        for sg in (1, -1):
            F = F.cut(rect(x - C.NUT_SLOT[2] / 2, x + C.NUT_SLOT[2] / 2, *sorted((sg * C.NUT_SLOT[0], sg * C.NUT_SLOT[1])),
                           C.SIDE_Z - 3.175 - 0.3, C.LIP_TOP + 1))
    out = rect(-10, MFL.L_X + 10, MFL.HALF_Y + 0.15, 200, -50, 50)           # the side screws' holes stop outside the old floor's edge:
    return F.cut(C.side_holes(roof=True).intersect(out.union(out.mirror('XZ'))))   # run on to 67 they nicked its top skin (0.35 deep)


def hardware():
    """the screws and nuts that pass the floor, as on the mule today: the brackets' M3 x 8 down into nuts (5.5 hexes, turned as the pockets)
    in the pockets; the shelf's
    M3 x 12 up from a head in the pocket. {name: Workplane}"""
    def zc(r, za, zb, x, y):
        return cq.Workplane('XY').add(cq.Solid.makeCylinder(r, zb - za, cq.Vector(x, y, za), cq.Vector(0, 0, 1)))
    base_top = Z_TOP + MU.BR_T
    W = None
    for x, y in MFL.bracket_holes():
        w = zc(1.4, base_top - 8.0, base_top, x, y).union(zc(2.85, base_top, base_top + 1.65, x, y)).union(cq.Workplane('XY').workplane(offset=Z_POCKET - 2.4).center(x, y).polygon(6, 5.5 / math.cos(math.radians(30))).extrude(2.4))
        W = w if W is None else W.union(w)
    S = None
    for x, y in PS.FEET:
        w = zc(2.85, Z_POCKET - 1.65, Z_POCKET, x, y).union(zc(1.4, Z_POCKET, Z_POCKET + 12.0, x, y))
        S = w if S is None else S.union(w)
    return {'bracket screws and nuts': W, 'shelf screws': S}


def section_I(F, x):
    """the second moment of the floor's cross-section at x about its own horizontal axis, mm4, from a 0.1 slice"""
    from OCP.GProp import GProp_GProps
    from OCP.BRepGProp import BRepGProp
    h = 0.1
    S = F.intersect(rect(x - h / 2, x + h / 2, -200, 200, -50, 50)).val()
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(S.wrapped, g)
    M = g.MatrixOfInertia()
    return M.Value(2, 2) / h, g.Mass() / h                      # about the y axis through the slice's centre: integral of (x2 + z2)


def sag(I):
    return 5 * W_SPAN * (MU.AX[1] - MU.AX[0]) ** 3 / (384 * E_PLA * I)


def check():
    bad = 0
    def ok(what, good, got=''):
        nonlocal bad
        bad += not good
        print(('PASS ' if good else 'FAIL ') + what + (': ' + got if got else ''), flush=True)
    F = floor()
    ok('the floor is one valid solid', len(F.solids().vals()) == 1 and F.val().isValid(), '%d solids' % len(F.solids().vals()))
    # stiffness: the weakest section, through a column of holes and pockets, against the old plate's through its holes
    xs = sorted({x for x, y, d, k in holes() if k == 'lattice'})
    xc = min(xs, key=lambda v: abs(v - 125.0))
    I_new, A_new = section_I(F, xc)
    I_mid, _ = section_I(F, xc + 7.5)
    I_old, _ = section_I(MFL.floor(), xc)
    ok('the sag between the axles, estimated at the weakest section, is under 0.5 (the target)', sag(I_new) < 0.5,
       'I %.0f mm4 through a hole column (%.0f between), sag %.2f mm at E %.0f, %.1f N on the span' % (I_new, I_mid, sag(I_new), E_PLA, W_SPAN))
    ok('control: the old 2.6 plate reads over 2 mm the same way', sag(I_old) > 2.0, 'I %.0f, sag %.2f mm' % (I_old, sag(I_old)))
    # the top is the floor it replaces: the same holes at the same places, the top face at the same height
    plate = rect(0, MFL.L_X, -MFL.HALF_Y, MFL.HALF_Y, Z_TOP - 0.5, Z_TOP).edges('|Z').fillet(MFL.R_CORNER)   # the old outline, no holes
    top_old = MFL.floor().intersect(plate)
    top_new = F.intersect(plate)
    dv = abs(top_new.val().Volume() - top_old.val().Volume())
    ok("the top's skin is the old floor's: every hole where it was (the spec every box and the shelf drop on)", dv < 1.0, 'differ by %.2f mm3' % dv)
    moved = floor().cut(cyl(5.1, Z_BOT - 1, Z_TOP + 1, 52.5, 7.5 + 7.5))
    dv0 = abs(moved.intersect(plate).val().Volume() - top_old.val().Volume())
    ok('control: one extra hole reads', dv0 > 1.0, '%.2f mm3' % dv0)
    # nothing below the belly's bottom; the ground clearance
    lo, hi = MB.extent(F, 0.2)
    ok('nothing below z -6: 5.15 off the ground, the belly\'s clearance', lo[2] >= Z_BOT - 1e-6, 'lowest %.2f, %.2f off the ground' % (lo[2], lo[2] + MU.OPTS['B']['belly']))
    # the hardware: the brackets' M3 x 8 reach a whole nut and end inside the pocket; the shelf's M3 x 12 head sits in it
    HWs = hardware()
    hit = vol(F, HWs['bracket screws and nuts'])
    ok("the brackets' M3 x 8 and their nuts sit in the holes and pockets, touching nothing of the floor", hit < 0.01, '%.3f mm3' % hit)
    end = Z_TOP + MU.BR_T - 8.0
    ok("each M3 x 8 passes its whole nut (2.4) and ends inside the pocket", end <= Z_POCKET - 2.4 and end > Z_BOT,
       'end at z %.1f, nut %.1f..%.1f, pocket bottom %.1f: room for up to an M3 x %.0f' % (end, Z_POCKET - 2.4, Z_POCKET, Z_BOT, Z_TOP + MU.BR_T - Z_BOT))
    v0 = vol(floor(with_pockets=False), HWs['bracket screws and nuts'])
    ok('control: without the pockets the nuts sit inside solid floor', v0 > 1.0, '%.1f mm3' % v0)
    hit = vol(F, HWs['shelf screws'])
    ok("the shelf's M3 x 12 heads sit in their pockets, touching nothing", hit < 0.01, '%.3f mm3' % hit)
    reach = Z_POCKET + 12.0 - Z_TOP
    ok("each shelf screw still goes %.1f into its foot's 9.4 of thread, as it does today" % reach, abs(reach - (12.0 - FLOOR)) < 1e-6 and reach <= 9.4)
    ok('a nut drops in its pocket and its corners can\'t turn in it', 5.5 < HEX_AF < 6.35, 'flats %.1f, corners 6.35' % HEX_AF)
    ok('control: a 6.5 pocket would let it turn', not (5.5 < 6.5 < 6.35))
    # every hole keeps its wall, and so does every pocket (its hex as the circle round its corners)
    hb = HW.walls(F, [(x, y, d, Z_POCKET + 2 * STEP + 0.05, Z_TOP) for x, y, d, _ in holes()], 'the holes over the pockets', mouth=0, quiet=True)
    hp = HW.walls(F, [(x, y, HEX_AC, Z_BOT + RAMP + 0.05, Z_POCKET - 0.05) for x, y, d, _ in holes()], 'the pockets', mouth=0, quiet=True)
    ok('every hole and every pocket keeps a 1.0 wall', not hb and not hp, '%d holes; broken: %s' % (len(holes()), (hb + hp)[:3]))
    ctl = floor(af=12.0)
    ok('control: 12 pockets run into each other', bool(HW.walls(ctl, [(x, y, HEX_AC, Z_BOT + RAMP + 0.05, Z_POCKET - 0.05) for x, y, d, _ in holes()][:40],
                                                                  'control', mouth=0, quiet=True)))
    # the mule: nothing of the floor in any part (the brackets sit on its top, the shelf's feet too)
    M = MB.mule()
    for k in ('brackets', 'motors', 'shafts', 'couplings', 'wheels', 'shelf'):
        v = vol(F, M[k])
        g = MB.gap(F, M[k]) if v < 0.001 else 0.0
        lim = 4.0 if k == 'wheels' else 0.0
        ok('it clears the %s%s' % (k, ' by 4' if lim else ''), v < 0.01 and g >= lim - 1e-6, 'gap %.2f, %.3f mm3' % (g, v))
    v = vol(F.translate((0, 0, 0.5)), M['brackets'])
    ok('control: raised 0.5 it cuts the brackets', v > 0.01, '%.1f mm3' % v)
    boxes = [n for n, b in MB.layout_boxes() if vol(F, rect(b[0] + 0.5, b[1] - 0.5, b[2] + 0.5, b[3] - 0.5, Z_TOP + 0.01, Z_TOP + 30)) > 0.01]
    ok("nothing stands up into a box's footprint but the lips (outside the cap)", not boxes, str(boxes))
    # the shell: its rim on the ledge, its wall clear of the body and the lips, its side screws in the lips' nuts
    S = C.shell()
    v = vol(F, S); g = MB.gap(F, S) if v < 0.001 else 0.0
    ok("the shell's rim stands on the ledge (touching, not cutting)", v < 0.01 and g < 0.01, 'gap %.3f, %.3f mm3' % (g, v))
    gw = MB.gap(F.intersect(rect(-10, 260, -80, 80, Z_LEDGE + 0.5, 20)), S)
    ok("the shell's wall clears the floor's edge and the lips by 0.2", gw >= 0.2, 'gap %.2f' % gw)
    v0 = vol(floor().union(rect(40, 210, Y_BODY, Y_LEDGE - 0.5, Z_LEDGE, Z_TOP)), S)
    ok('control: the body run out to 77.5 cuts the shell\'s wall', v0 > 0.01, '%.1f mm3' % v0)
    sw = C.belly_hardware()['side screws']
    hit = vol(sw, F) + vol(sw, S)
    ok("the shell's side screws and their nuts sit in the lips' holes and slots", hit < 0.05, '%.3f mm3' % hit)
    # lifts off, goes on: the shell straight up; the floor's swap is the motors off first (said, not checked)
    hit = [k for k, p in list(M.items()) if vol(C.shell().translate((0, 0, 30)), p) > 0.01]
    lo2, hi2 = MB.extent(F, 0.2); size = hi2 - lo2
    ok("it fits the K2's bed (with 4 to spare)", max(size[0], size[1]) <= 296, '%.0f x %.0f x %.1f' % tuple(size))
    return bad


def weight():
    F = floor()
    v = F.val().Volume()
    return dict(solid_cm3=v / 1000, solid_g=v / 1000 * MB.M_PLA * 1000 if MB.M_PLA < 0.01 else v * MB.M_PLA)


def export():
    from export import write_stl, health
    out = os.path.join(config.TWIN_OUT, 'print-mule'); os.makedirs(out, exist_ok=True)
    F = floor().translate((0, 0, -Z_BOT))                    # bottom on the bed, as drawn
    p = os.path.join(out, 'mule_floor_thick.stl')
    write_stl(F.val().wrapped, p, lin=0.01, ang=0.1)
    good, msg = health(p)
    if not good:
        from export import tidy
        print('tidy: max deviation', tidy(p)); good, msg = health(p)
    print(p, 'mesh report:', 'ok' if good else 'BAD', msg)
    return 0 if good else 1


def view():
    import json
    pub = os.path.join(config.TWIN_OUT, 'print-mule-floor-thick', 'view'); os.makedirs(pub, exist_ok=True)
    M = MB.mule()
    data = dict(new=MB.mesh(floor(), 0.05), old=MB.mesh(MFL.floor(), 0.05), belly=MB.mesh(C.belly(), 0.05),
                hw=MB.mesh(hardware()['bracket screws and nuts'].union(hardware()['shelf screws']), 0.05),
                old_hw=MB.mesh(C.under_floor(), 0.05), shell=MB.mesh(C.shell(), 0.08))
    for k in ('brackets', 'motors', 'wheels', 'shafts', 'couplings', 'shelf'):
        data[k] = MB.mesh(M[k], 0.2)
    xs = sorted({x for x, y, d, k in holes() if k == 'lattice'})
    xc = min(xs, key=lambda v: abs(v - 125.0))
    F = floor()
    I_new, _ = section_I(F, xc); I_old, _ = section_I(MFL.floor(), xc)
    meta = dict(checks=open(os.path.join(HERE, 'mule_floor_thick_checks.txt'), encoding='utf-8').read(), I_new=I_new, I_old=I_old, sag_new=sag(I_new), sag_old=sag(I_old), w_span=W_SPAN, E=E_PLA, ground=-MU.OPTS['B']['belly'],
                volume_cm3=F.val().Volume() / 1000, holes=len(holes()))
    tpl = open(os.path.join(HERE, 'mule_floor_thick_view_template.html'), encoding='utf-8').read()
    open(os.path.join(pub, 'index.html'), 'w', encoding='utf-8').write(tpl.replace('/*DATA*/', 'window.META=' + json.dumps(meta) + ';'))
    json.dump(dict(mesh=data, boxes=MB.box_meshes()), open(os.path.join(pub, 'mule_floor_thick_mesh.json'), 'w'))
    print('wrote', pub, json.dumps(meta))
    return 0


if __name__ == '__main__':
    a = sys.argv[1:2]
    if a == ['view']:
        sys.exit(view())
    b = check()
    sys.exit(b if a == ['check'] else b + export())
