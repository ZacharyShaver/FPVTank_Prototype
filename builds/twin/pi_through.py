"""A Pi 5 box on today's pattern, built on the box that fit (2026-11-22): a first look, for Zach to judge; not yet for the printer.

Zach, 2026-11-22: the 11-09 sleeve "literal print failed ... its also really out of date"; "the original bottom part of that was printed and
that worked really well ... do a quick redesign on what you think i would want ... Update it to fit our new standards". Then, on the first
draft (plain rings on a flat floor): "it looks like you compeltely missed the bottom section that we made previously. It was a good fit".

So the body IS that box: `pi_box_base_bored.stl`, the rpi5 base from his last robot with its four rings bored to 4.75 (pi_box.py). Its
bottom 9 mm is the ring test he printed on 11-08 ("perfect fit"): the 3.0 floor with its SD-card notch, the bored rings, the nubs on the
walls that locate the board, and above them the walls' own port windows and vent slots, which his Pi has used. Loaded as an exact solid
and left as it is. Added round it, today's standards:
  under it   a 0.7 plate, so the floor is 3.7 like every box today and a head pocket keeps 1.8 under the head
  floor      four M3 x 8 dropped in from inside through 6.4 x 1.9 head pockets into nuts under the modular floor, at floor-grid spots
             clear of the rings and the SD notch. No pegs: the box prints floor down, as the ring test did, and a peg under it would
             hang (the IMU cradle does the same)
  top        a 3.0 plate on the base's rim, four M3 x 10 sunk 1.9 into posts on the base's long walls, a slot over the GPIO header for
             the Dupont plugs, the floor's holes elsewhere (stacking, a clip)
  vents      the base's own wall slots (unchanged); no diamonds are cut into the tested walls
Not changed: anything inside the base.

Frame: the base's middle at x 0, y 0 (pi_box's frame moved by (-49.25, -32.8)); x from the SD end to the USB end, y from the HDMI side
to the GPIO side, z up from the floor's underside. * = picked.
"""
import base64, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import numpy as np
import cadquery as cq
import config
import kit
from export import write_stl, health
from peg_test import rect, cyl, vol, FLOOR, PITCH, mesh_of
import part_boxes as BX
import pack_corners as PC
import pack_stack as PS
import pack_through as T
import esc_through as ET
import pi_box as PB
import hole_walls as HW
import modular_floor as MF
import overhangs as OH

BASE_STL = os.path.join(PB.PRINT, 'pi_box_base_bored.stl')
CX, CY = 49.25, 32.8                          # the base's middle, in pi_box's frame
L, W = 98.5, 65.6                             # the base's outside
R_BASE = 7.8                                  # its outside corners (read off its outline at z 20)
A_, B_ = 91.5, 59.6                           # its inside
PLATE = 0.7                                   # * under the base: 3.0 + 0.7 = 3.7, today's box floor
Z0 = FLOOR + PLATE                            # the base's underside
FLOOR_TOP = Z0 + PB.FLOOR_TOP                 # 6.3
BOARD_Z = Z0 + PB.RING_TOP                    # 8.8: the board on the rings
HAT_TOP = BOARD_Z + PB.STACK_HAT              # 33.8
PLUG_TOP = BOARD_Z - PB.HEAD_H + PB.STACK_ALL  # 60.8
RIM_Z = Z0 + PB.RIM                           # 39.8: the base's rim
TOP_T = BX.LID_T
RINGS = [(x - CX, y - CY) for x, y in PB.RINGS]
SCREWS = [(x, y) for x in (-30.0, 30.0) for y in (-22.5, 22.5)]   # * floor-grid spots: 8.97 and 10.97 from the nearest ring
LIP = T.LIP
CB_D = T.CB_D
POST_OUT = 4.25                               # * how far a post stands off the base's long wall: the top's 6.4 pocket keeps 1.0 of wall
PX = L / 2 - CB_D / 2 - 1.0 - 0.05            # 44.0
PY = W / 2                                    # 32.8: the pilot on the wall's outer face, half in the wall, half in the post
POST_X = (PX - CB_D / 2 - 1.05, L / 2)        # the post's x span
PILOT_DEEP = PC.PILOT_DEEP
HDR = ((PB.HDR_X[0] - CX - 1.5, PB.HDR_X[1] - CX + 1.5), (PB.HDR_Y[0] - CY - 1.5, W / 2 + POST_OUT))   # * the top's slot over the GPIO header
HAT = (65.0, 56.0)
# the camera cable's slot (2026-11-27; Zach: "Yes, top slot"). The IMX219's 200 mm cable plugs into one of the two camera sockets on the
# HDMI-side edge by the Ethernet and rises straight up through the HAT's notch (his photos). The sockets are read off his Pi model
# (pi_box's frame x 54.20-57.70 and 60.40-63.90, y 5.26-21.96, 5.5 tall off the board's underside). The slot spans both sockets with
# room each way, so its fit hangs on neither the cable's width nor which socket, and it runs out through the top's HDMI-side edge, so
# the top drops on round a cable already plugged in (the camera end can't pass a slot).
CAM_X = (4.95, 14.65)                         # both sockets, this frame
CAM_Y = (-27.54, -10.84)
CAM_TOP = 5.5                                 # over the board's underside
CAM_ROOM = 3.0                                # * past each socket's outer side: 15.7 across, as printed 2026-11-27. Zach 2026-11-29 found it
                                              # "too wide"; 1.0 (11.7, the HAT's notch as drawn) was drawn and checked, then parked: "Lets leave
                                              # the pi box, its working well"
CAM_SLOT = ((CAM_X[0] - CAM_ROOM, CAM_X[1] + CAM_ROOM), CAM_Y[1] + 2.0)   # across both sockets, 2 past their inner end
# The hold-down (2026-11-27). On the bench the stack moved up and down under the top, "a good chunk of space" (L37); it can't screw to the
# floor, the HAT's standoffs take the Pi's holes. Zach: "Yes, fingers + TPU tips". His caliper: the HAT's four corner screw heads sit 10.0
# under the base's rim (all four), 4.1-4.25 across. So STACK_HAT's 25 ran to the Hailo card's top, not the HAT board: the heads are 6 lower
# than the model had them. A PLA finger under the top stands over each head, a TPU tip plugs into it from below, and the tip's one blade (the
# tested clip's: 1.2 thick, 45 degrees, 1.5 of travel, pressed 0.75) lands on the head. The heads sit over the Pi's own holes, so the press
# goes down the standoffs onto the rings. Two heads are 2 from the header slot's ends and one 1.6 from the camera slot's, so each finger
# stands off its head toward solid top and the blade reaches back over the head.
HOLD_A = 10.0                                 # his caliper: the base's rim down to the top of each HAT corner screw head, all four
HAT_HEAD_D = 4.25                             # his caliper, 4.1-4.25 across (the larger, for clearances)
HAT_HEAD_H = 1.75                             # * an M2.5 pan head (ISO 7045); it only places the HAT board for the checks
HEAD_TOP = RIM_Z - HOLD_A                     # 29.8
HAT_BOARD = HEAD_TOP - HAT_HEAD_H             # 28.05: the HAT board's top
CARD = (42.0, 22.0)                           # * the Hailo card on the HAT's middle, read off his photo; the model's HAT_TOP is its top
TIP_T, TIP_RISE, TIP_SQ = 1.2, 1.5, 0.75      # the tested clip's blade (spring_stack BLADE, CLIP_RISE, SQUEEZE; in the ESC box, 11-11)
TIP_BODY, TIP_D, PRONG = 2.25, 4.6, 3.0       # its solid stop, its depth, its prong across (spring_stack CLIP_BODY, CLIP_D, PRONG)
TIP_ROOT = 1.0                                # * the blade's root, past the prong's middle, so the blade leans back over it
TIP_SEAT = HEAD_TOP + (TIP_RISE - TIP_SQ) + TIP_BODY    # 32.8: the finger's end
FINGER_D = BX.HOLE + 2 * 1.4                  # 7.9: the prong's 5.1 hole with 1.4 round it (the redraws that printed: about 1.4 round a hole)
HOLE_DEEP = BX.PEG_LONG + 0.6                 # * the prong's 2.4 and room past its end
# each (head, side): the finger stands off the head along x, toward the USB end (+1) or the SD end (-1), away from the slots
HOLD = [((x, y), (1 if x > 0 else -1)) for x, y in RINGS]
HOLD_OFF = {1: 3.0, -1: 2.5}                  # * the finger's middle off its head: clear of the slots by 0.6, of the SD-end wall by 0.5


def rrect(hx, hy, z0, z1, r):
    return rect(-hx, hx, -hy, hy, z0, z1).edges('|Z').fillet(r)


def base():
    """his tested box, as an exact solid in this frame (its two bodies joined first, as box() does)"""
    import manifold3d as M, trimesh
    m = trimesh.load(BASE_STL)
    B = None
    for p in m.split(only_watertight=False):
        q = M.Manifold(M.Mesh(vert_properties=np.asarray(p.vertices + [-CX, -CY, Z0], np.float32), tri_verts=np.asarray(p.faces, np.uint32)))
        B = q if B is None else B + q
    MF_OF['base'] = B
    out = B.to_mesh(); path = os.path.join(config.TWIN_OUT, 'pi_through_base_exact.stl')
    trimesh.Trimesh(np.asarray(out.vert_properties)[:, :3], np.asarray(out.tri_verts), process=True).export(path)
    return BX.W(cq.Shape.cast(kit.part('pi_base_exact', path)))


def corners():
    return [(sx * PX, sy * PY) for sx in (-1, 1) for sy in (-1, 1)]


def posts(z0, z1):
    F = None
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = rect(*sorted((sx * POST_X[0], sx * POST_X[1])), *sorted((sy * (B_ / 2), sy * (W / 2 + POST_OUT))), z0, z1)
            p = p.edges('|Z and %sY' % ('>' if sy > 0 else '<')).fillet(1.0)
            F = p if F is None else F.union(p)
    return F


def _mf(w):
    """a cadquery solid as a manifold mesh"""
    import manifold3d as M
    import trimesh
    V, F = mesh_of(w, 0.02)
    t = trimesh.Trimesh(np.asarray(V, float), np.asarray(F).reshape(-1, 3), process=True)   # cadquery's tessellation repeats vertices per face: merge them
    t.merge_vertices(digits_vertex=5)
    m = M.Manifold(M.Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))
    assert m.status() == M.Error.NoError and m.volume() > 0, 'not a closed mesh: %s' % m.status()
    return m


BOX_STL = os.path.join(config.TWIN_OUT, 'pi_through_box_exact.stl')
MF_OF = {}       # path -> the manifold it was written from


# OCC's booleans on a solid sewn from this 62k-triangle mesh gave wrong volumes (a control cut read as untouched, 2026-11-22), so every
# check that touches the box runs on the manifold the box was made from.
def mvol(m, w):
    """mm3 of a manifold m inside a cadquery solid w"""
    return (m ^ _mf(w)).volume()


def pi_mf():
    import manifold3d as M, trimesh
    t = trimesh.load(PB.PI_BARE); t.merge_vertices()
    V = np.asarray(t.vertices, float)
    V = np.c_[V[:, 0], -V[:, 2], V[:, 1]] + [PB.PI_DX - CX, PB.PI_DY - CY, BOARD_Z + MODEL_DZ]    # rotate 90 about x, as pi_solid()
    m = M.Manifold(M.Mesh(vert_properties=np.asarray(V, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))
    return m if m.status() == M.Error.NoError and m.volume() > 0 else None


def mwalls(m, holes, label, wall=HW.WALL):
    """hole_walls.walls(), on the manifold"""
    bad = []
    for x, y, d, z0, z1 in holes:
        R = HW.ring(x, y, d, z0, z1, mouth=0.0, wall=wall)
        full = R.val().Volume(); got = mvol(m, R)
        if full - got > 0.02 * full:
            bad.append((x, y, full - got, 100 * (full - got) / full))
    print('  %-58s %s' % (label, 'whole' if not bad else 'BROKEN at ' + ', '.join('(%.0f, %.1f) %.1f mm3, %.0f %% of the ring' % b for b in bad)))
    return bad


def box(extra=None, path=None):
    """the tested base joined to its plate and posts, cut for pilots and pockets. The base's mesh is two watertight bodies meeting at
    z 28.5 (pi_box.py: not a valid exact solid), so the joins run on meshes (manifold3d), and the result comes back as an exact solid"""
    import manifold3d as M, trimesh
    m = trimesh.load(BASE_STL)
    parts = [M.Manifold(M.Mesh(vert_properties=np.asarray(p.vertices + [-CX, -CY, Z0], np.float32), tri_verts=np.asarray(p.faces, np.uint32)))
             for p in m.split(only_watertight=False)]
    B = parts[0]
    for q in parts[1:]:
        B = B + q
    add = rrect(L / 2 - 0.2, W / 2 - 0.2, FLOOR, Z0 + 0.3, R_BASE - 0.2).union(posts(FLOOR, RIM_Z))
    cut = None
    for x, y in corners():
        c = cyl(PC.PILOT, RIM_Z - PILOT_DEEP, RIM_Z + 1.0, x, y); cut = c if cut is None else cut.union(c)
    for x, y in SCREWS:
        cut = cut.union(cyl(CB_D, FLOOR + LIP, FLOOR_TOP + 1.0, x, y)).union(cyl(T.CLEAR, FLOOR - 1.0, FLOOR + LIP + 0.5, x, y))
    if extra is not None:
        cut = cut.union(extra)
    R = (B + _mf(add)) - _mf(cut)
    MF_OF[path or BOX_STL] = R
    out = R.to_mesh()
    tm = trimesh.Trimesh(np.asarray(out.vert_properties)[:, :3], np.asarray(out.tri_verts), process=True)
    path = path or BOX_STL
    tm.export(path)
    kit._cache.pop(path, None)
    return BX.W(cq.Shape.cast(kit.part(os.path.basename(path), path)))


def top_holes():
    """the floor's 5.1 holes in the top, but where the header slot or the camera slot would bite their walls"""
    keep, m = [], BX.HOLE / 2 + 1.5
    for x, y in BX.grid((-30.0, -15.0, 0.0, 15.0, 30.0)) + [(x, y) for x in (-30.0, -15.0, 0.0, 15.0, 30.0) for y in (-22.5,)]:
        if HDR[0][0] - 3 < x < HDR[0][1] + 3 and y > HDR[1][0] - 3:
            continue
        if CAM_SLOT[0][0] - m < x < CAM_SLOT[0][1] + m and y < CAM_SLOT[1] + m:
            continue
        keep.append((x, y))
    return keep


def top_without_cam_slot():
    return top(cam=False)


def cam_column():
    """the space the camera cable rises through: both sockets' footprint, from their tops to over the top"""
    return rect(*CAM_X, *CAM_Y, BOARD_Z + MODEL_DZ + CAM_TOP + 0.2, RIM_Z + TOP_T + 1.0)


def top(cam=True, hold=False, offset=True):
    """the top; hold adds the four fingers (2026-11-27). offset=False stands each finger right over its head (the control)"""
    z0, z1 = RIM_Z, RIM_Z + TOP_T
    Tp = rrect(L / 2, W / 2, z0, z1, R_BASE)
    if hold:
        Tp = Tp.union(fingers(offset))
    for sx in (-1, 1):
        for sy in (-1, 1):
            Tp = Tp.union(rect(*sorted((sx * POST_X[0], sx * POST_X[1])), *sorted((sy * (W / 2 - 3.0), sy * (W / 2 + POST_OUT))), z0, z1)
                          .edges('|Z and %sY' % ('>' if sy > 0 else '<')).fillet(1.0))
    Tp = Tp.cut(rect(*HDR[0], HDR[1][0], HDR[1][1] + 1, z0 - 1, z1 + 1))
    if cam:
        Tp = Tp.cut(rect(*CAM_SLOT[0], -(W / 2 + 1.0), CAM_SLOT[1], z0 - 1, z1 + 1))
    for x, y in top_holes():
        Tp = BX.through(Tp, x, y, z0 - 1.0, z1)
    for x, y in corners():
        Tp = Tp.cut(cyl(T.CLEAR, z0 - 1.0, z1 + 1.0, x, y)).cut(cyl(CB_D, z1 - ET.TOP_CB, z1 + 1.0, x, y))
    return Tp


MODEL_DZ = 0.1                                # the Pi model's board underside reads 0.1 under its origin


def pi_solid():
    s = BX.W(cq.Shape.cast(kit.part('pi5', PB.PI_BARE)))
    return s.rotate((0, 0, 0), (1, 0, 0), 90).translate((PB.PI_DX - CX, PB.PI_DY - CY, BOARD_Z + MODEL_DZ))


def stack(hat_screws=False):
    """the HAT (its board at his caliper's height, the Hailo card up to his 25), the Dupont plugs, the screw heads under the Pi; and with
    hat_screws, the HAT's four corner screw heads too. Until 2026-11-27 the HAT was one slab at the 25 (the card's top), 6 too high at its corners"""
    hx = (RINGS[0][0] + RINGS[2][0]) / 2
    hat = rect(hx - HAT[0] / 2, hx + HAT[0] / 2, -HAT[1] / 2, HAT[1] / 2, HAT_BOARD - 1.6, HAT_BOARD)
    hat = hat.cut(rect(CAM_X[0] - 1.0, CAM_X[1] + 1.0, -HAT[1], CAM_Y[1] + 1.0, HAT_BOARD - 3, HAT_BOARD + 1))   # its notch over the camera sockets (his photos; shown, not sized from)
    hat = hat.union(rect(hx - CARD[0] / 2, hx + CARD[0] / 2, -CARD[1] / 2, CARD[1] / 2, HAT_BOARD, HAT_TOP))
    plugs = rect(PB.HDR_X[0] - CX, PB.HDR_X[1] - CX, PB.HDR_Y[0] - CY, PB.HDR_Y[1] - CY, HAT_BOARD, PLUG_TOP)
    heads = PC.union(cyl(PB.HEAD_D, BOARD_Z - PB.HEAD_H, BOARD_Z, x, y) for x, y in RINGS)
    if hat_screws:
        return hat, plugs, heads, hat_heads()
    return hat, plugs, heads


def hat_heads():
    return PC.union(cyl(HAT_HEAD_D, HAT_BOARD, HEAD_TOP, x, y) for x, y in RINGS)


def hold_at():
    """(finger middle (x, y), side) for each corner"""
    return [((hx + s * HOLD_OFF[s], hy), s) for (hx, hy), s in HOLD]


def tip_local():
    """one TPU tip as the tested clip draws it: seat at z 0, prong down, blade up; u along its length, the prong's middle at u 0, the blade
    leaning toward -u from its root, so it lands about 2.5 back from the prong. Squeezed flat, the blade lies in its notch and the body stops it"""
    import math
    t, d = TIP_T, TIP_D / 2
    w, rise, zb = t * math.sqrt(2), TIP_RISE + t, TIP_BODY - t
    notch = TIP_ROOT - (w + rise * math.sqrt(2) + 0.3)
    u0, u1 = notch - 0.5, PRONG / 2 + 1.0
    F = rect(u0, u1, -d, d, 0.0, TIP_BODY).cut(rect(notch, TIP_ROOT, -d - 1, d + 1, zb, TIP_BODY + 1))
    pts = [(TIP_ROOT + 0.2, zb - 0.2), (TIP_ROOT + 0.2 - w, zb - 0.2), (TIP_ROOT - w - rise, zb + rise), (TIP_ROOT - rise, zb + rise)]
    P = [cq.Vector(u, -d, z) for u, z in pts]
    F = F.union(BX.W(cq.Solid.extrudeLinear(cq.Wire.makePolygon(P + [P[0]]), [], cq.Vector(0, 2 * d, 0))))
    F = F.union(rect(-PRONG / 2, PRONG / 2, -d, d, -BX.PEG_LONG, 0.3))
    return F


TIP_REACH = TIP_ROOT - TIP_T * 2 ** 0.5 / 2 - (TIP_RISE + TIP_T)   # the blade's tip middle along u: about -2.55


def tips(lift=0.0):
    """the four tips where they sit: prong up into each finger, blade down on its head (drawn free, so it overlaps the head by the squeeze)"""
    out = []
    for (fx, fy), s in hold_at():
        t = tip_local().rotate((0, 0, 0), (1, 0, 0), 180)                   # prong up, blade down
        if s < 0:
            t = t.rotate((0, 0, 0), (0, 0, 1), 180)                          # blade back toward +x
        out.append(t.translate((fx, fy, TIP_SEAT + lift)))
    return PC.union(out)


def fingers(offset=True):
    F = None
    for (fx, fy), s in (hold_at() if offset else [(h, s) for h, s in HOLD]):
        f = cyl(FINGER_D, TIP_SEAT, RIM_Z + 0.5, fx, fy).cut(cyl(BX.HOLE, TIP_SEAT - 1.0, TIP_SEAT + HOLE_DEEP, fx, fy))
        F = f if F is None else F.union(f)
    return F


def strip():
    hx, hy = L / 2 + 6.0, W / 2 + POST_OUT + 3.0
    F = rect(-hx, hx, -hy, hy, 0.0, FLOOR).edges('|Z').fillet(3.0)
    ox, oy = MF.lattice()
    for i in range(-6, 7):
        for j in range(-5, 5):
            x, y = ox + i * PITCH, oy + j * PITCH
            if abs(x) + BX.HOLE / 2 + 1.5 < hx and abs(y) + BX.HOLE / 2 + 1.5 < hy:
                F = BX.through(F, x, y, 0.0, FLOOR)
    return F


def build():
    hat, plugs, heads, hheads = stack(hat_screws=True)
    cx, cy = (CAM_X[0] + 3.5 / 2), (CAM_Y[0] + CAM_Y[1]) / 2
    cam = rect(cx - 0.15, cx + 0.15, cy - 6.0, cy + 6.0, BOARD_Z + MODEL_DZ + CAM_TOP - 2.5, RIM_Z + TOP_T + 10.0)   # the cable, drawn 12 wide in the first socket (to show)
    return dict(strip=strip(), box=box(), pi=pi_solid(), hat=hat, plugs=plugs, heads=heads, top=top(hold=True), cam=cam, hat_heads=hheads, tips=tips(),
                top_printed=top(),
                fscrews=PC.union(PC.screw(x, y, FLOOR + LIP, T.FLOOR_L) for x, y in SCREWS), nuts=PC.union(PC.nut(x, y) for x, y in SCREWS),
                tscrews=PC.union(PC.screw(x, y, RIM_Z + TOP_T - ET.TOP_CB, ET.TOP_SCREW) for x, y in corners()))


def check(A):
    ok = True

    def line(what, good, got=''):
        nonlocal ok
        ok &= bool(good)
        print('  %-86s %s %s' % (what, got, 'ok' if good else 'FAIL'))
    B = base()
    print('--- the tested box is untouched inside')
    inside = rect(-A_ / 2 + 0.3, A_ / 2 - 0.3, -B_ / 2 + 0.3, B_ / 2 - 0.3, Z0 + 0.35, RIM_Z - 0.1)   # over the plate's 0.3 overlap, which closes the
                                                                                                        # bottoms of the floor's own through-holes (ring bores, SD notch)
    import manifold3d as M
    BM = MF_OF['base'] if 'base' in MF_OF else None
    d = mvol(MF_OF[BOX_STL], inside) - mvol(BM, inside)
    pk = PC.union(cyl(CB_D, FLOOR + LIP, FLOOR_TOP + 1.0, x, y).union(cyl(T.CLEAR, FLOOR - 1.0, FLOOR + LIP + 0.5, x, y)) for x, y in SCREWS)
    expect = -mvol(BM, pk.intersect(inside))
    line('inside the base, only the four pockets changed (%.1f mm3 out; the pockets account for %.1f)' % (-d, -expect), abs(d - expect) < 1.0 and mvol(BM, inside) > 0)
    pockets = PC.union(cyl(CB_D, FLOOR_TOP - 0.3, FLOOR_TOP - 0.1, x, y) for x, y in SCREWS)
    line('the head pockets are cut: no plastic just under the floor\'s top where they are', mvol(MF_OF[BOX_STL], pockets) < 1e-3 and mvol(BM, pockets) > 1, '')
    print('--- seated (his Pi model, the HAT, his screw heads in the bores)')
    BX_M, PI_M = MF_OF[BOX_STL], pi_mf()
    usb = rect(A_ / 2 + 0.5, L, -W / 2, W / 2, BOARD_Z, BOARD_Z + 20)          # the USB end's window edges, x 46.25 on
    if PI_M is not None:
        v_all = (BX_M ^ PI_M).volume(); v_usb = ((BX_M ^ _mf(usb)) ^ PI_M).volume()
    else:
        v_all, v_usb = vol(A['box'], A['pi']), vol(A['box'].intersect(usb), A['pi'])
    line('the Pi model clears the base, but for its USB housings on the USB window\'s edges (%.2f mm3, 0.1 deep; the window his Pi used)' % v_usb,
         v_all - v_usb < 1e-3 and v_usb < 0.3, '%.3f mm3 elsewhere' % (v_all - v_usb))
    for b in ('heads', 'hat', 'strip', 'fscrews', 'tscrews'):
        v = mvol(BX_M, A[b]); line('the box clears the %s (on the mesh)' % b, v < 1e-3, '%.3f mm3' % v)
    for a, b in (('top', 'hat'), ('top', 'plugs'), ('top', 'pi'),
                 ('fscrews', 'strip'), ('fscrews', 'heads'), ('nuts', 'strip'), ('tscrews', 'top')):
        v = vol(A[a], A[b]); line('the %s clears the %s' % (a, b), v < 1e-3, '%.3f mm3' % v)
    v = (BX_M ^ PI_M.translate([0, 0, -0.5])).volume() if PI_M is not None else vol(A['box'], A['pi'].translate((0, 0, -0.5)))
    line('control: the Pi 0.5 lower meets the rings', v > 1e-3, '%.2f mm3' % v)
    v = vol(rrect(L / 2, W / 2, Z0, RIM_Z, R_BASE).cut(rect(-A_ / 2, A_ / 2, -B_ / 2, B_ / 2, FLOOR_TOP, 99)), A['pi'])
    line('control: the base with its port windows filled meets the Pi\'s ports', v > 1, '%.0f mm3' % v)
    print('  the board on the rings at %.1f; the top of the Hailo card %.1f, %.1f under the top; the corner screws of the HAT %.1f under it; the plugs stand %.1f through its slot' % (BOARD_Z, HAT_TOP, RIM_Z - HAT_TOP, HOLD_A, PLUG_TOP - RIM_Z - TOP_T))
    print('--- the camera cable (2026-11-27): straight up from either socket, out through the top\'s slot')
    col = cam_column()
    v = mvol(BX_M, col); line('the box leaves the cable\'s column open, from the sockets\' tops up', v < 1e-3, '%.3f mm3' % v)
    for b in ('top', 'plugs', 'tscrews'):
        v = vol(A[b], col); line('the %s leaves it open' % b, v < 1e-3, '%.3f mm3' % v)
    v = vol(A['pi'], col); line('nothing of the Pi model stands in it', v < 1e-3, '%.3f mm3' % v)
    v = vol(top_without_cam_slot(), col); line('control: the top without its camera slot closes the column', v > 1, '%.0f mm3' % v)
    gap = min(CAM_X[0] - CAM_SLOT[0][0], CAM_SLOT[0][1] - CAM_X[1])
    line('the slot clears the sockets by %.1f along the board, %.1f past their inner end, and runs out through the top\'s edge' % (gap, CAM_SLOT[1] - CAM_Y[1]), gap >= CAM_ROOM - 1e-9)
    v = vol(A['top'], rect(*CAM_SLOT[0], -(W / 2 + 0.5), -(W / 2 - 0.5), RIM_Z - 1, RIM_Z + TOP_T + 1)); line('the slot is open at the edge of the top (no plastic in its mouth)', v < 1e-3, '%.3f mm3' % v)
    print('--- the hold-down (2026-11-27): a finger over each HAT corner screw, a TPU tip plugged in from below, its blade on the head')
    hh, tp = A['hat_heads'], A['tips']
    v = vol(tp, hh); v_up = vol(tips(lift=TIP_SQ + 0.01), hh)
    line('each blade, drawn free, reaches %.2f past its head (the squeeze); lifted %.2f it clears' % (TIP_SQ, TIP_SQ + 0.01), v > 0.05 and v_up < 1e-3, '%.2f mm3 drawn, %.3f lifted' % (v, v_up))
    for (hx, hy), s in HOLD:
        sq = vol(tp, cyl(HAT_HEAD_D, HAT_BOARD, HEAD_TOP + 0.01, hx, hy))
        line('  head (%+.1f, %+.1f): its blade presses it (%.2f mm3 of the free blade in it)' % (hx, hy, sq), sq > 0.05)
    body_face = TIP_SEAT - TIP_BODY
    line('the tips\' bodies (the stops) stand %.2f over the heads: each blade folds flat before its body touches' % (body_face - HEAD_TOP), abs(body_face - HEAD_TOP - (TIP_RISE - TIP_SQ)) < 1e-6)
    for b, w in (('plugs', A['plugs']), ('camera column', cam_column()), ('HAT and Hailo card', A['hat']), ('Pi model', A['pi'])):
        v1, v2 = vol(tp, w), vol(fingers(), w)
        line('the tips and fingers clear the %s' % b, v1 < 1e-3 and v2 < 1e-3, '%.3f / %.3f mm3' % (v1, v2))
    v1, v2 = mvol(BX_M, tp), mvol(BX_M, fingers())
    line('the tips and fingers clear the box (its walls and the nubs that locate the board)', v1 < 1e-3 and v2 < 1e-3, '%.3f / %.3f mm3' % (v1, v2))
    g = max(vol(tp, A['plugs'].translate((dx, 0, 0))) for dx in (-1.0, 1.0))
    line('  control: the plugs 1.0 longer at either end meet a tip', g > 1e-3, '%.2f mm3' % g)
    def footprint(off):
        return PC.union(cyl(FINGER_D, RIM_Z - 0.3, RIM_Z, fx, fy) for (fx, fy), s in (hold_at() if off else HOLD))
    solid = top().intersect(rect(-L, L, -W, W, RIM_Z, RIM_Z + 0.3)).translate((0, 0, -0.3))   # the plate's own solid, just under its face
    miss = footprint(True).cut(solid).val().Volume(); miss0 = footprint(False).cut(solid).val().Volume()
    line('every finger stands on solid top, none over a slot (it prints standing on the plate)', miss < 1e-3, '%.3f mm3 over a gap' % miss)
    line('control: fingers right over their heads would stand partly over the slots', miss0 > 0.1, '%.2f mm3 over a gap' % miss0)
    v = vol(tp, A['top']); line('only the prongs\' corners squeeze into the fingers\' 5.1 holes', 0.02 < v < 8.0, '%.2f mm3' % v)
    print('  the fingers %.1f long, %.1f across; four tips about %.0f long, printed lying on their %.1f side' % (RIM_Z - TIP_SEAT, FINGER_D,
          tip_local().val().BoundingBox().xlen, TIP_D))
    print('--- the screws')
    tail = T.FLOOR_L - LIP - FLOOR - PC.NUT_H
    line('floor: M3 x 8 through 1.8 and the 2.6 floor, the nut full, %.1f past it' % tail, tail >= 0.5)
    for x, y in SCREWS:
        dmin = min(np.hypot(x - rx, y - ry) for rx, ry in RINGS)
        line('floor screw at (%+.0f, %+.1f): %.1f from the nearest ring' % (x, y, dmin), dmin > CB_D / 2 + PB.RING_OD / 2 + 1.0)
    thread = ET.TOP_SCREW - (TOP_T - ET.TOP_CB)
    line('top: M3 x 10 sunk %.1f, %.1f of thread in the %.1f pilot' % (ET.TOP_CB, thread, PILOT_DEEP), 8.0 <= thread <= PILOT_DEEP - 0.5)
    print('--- hole walls (K49)')
    ok &= not mwalls(BX_M, [(x, y, PC.PILOT, RIM_Z - PILOT_DEEP, RIM_Z) for x, y in corners()], 'box: the posts\' 3.1 pilots (in the wall and post)', wall=1.4)
    ok &= not mwalls(BX_M, [(x, y, CB_D, FLOOR + LIP, FLOOR_TOP) for x, y in SCREWS], 'box: the floor\'s head pockets')
    ok &= not mwalls(BX_M, [(x, y, T.CLEAR, FLOOR, FLOOR + LIP) for x, y in SCREWS], 'box: the 3.5 holes under them')
    ok &= not HW.walls(A['top'], [(x, y, CB_D, RIM_Z + TOP_T - ET.TOP_CB, RIM_Z + TOP_T) for x, y in corners()], 'top: the head pockets', mouth=0.0)
    ok &= not HW.walls(A['top'], [(x, y, T.CLEAR, RIM_Z, RIM_Z + TOP_T - ET.TOP_CB) for x, y in corners()], 'top: the 3.5 holes under them', mouth=0.0)
    ok &= not HW.walls(A['top'], [(x, y, BX.HOLE, RIM_Z, RIM_Z + TOP_T) for x, y in top_holes()], 'top: its 5.1 holes, by the header and camera slots')
    ok &= not HW.walls(A['top'], [(fx, fy, BX.HOLE, TIP_SEAT, TIP_SEAT + HOLE_DEEP) for (fx, fy), s in hold_at()], 'top: the fingers\' 5.1 holes for the tips\' prongs', mouth=0.0)
    cutback = A['top'].cut(PC.union(rect(fx + BX.HOLE / 2 + 0.55, fx + 9, fy - 9, fy + 9, TIP_SEAT - 1, RIM_Z - 0.01) for (fx, fy), s in hold_at()))
    bad = HW.walls(cutback, [(fx, fy, BX.HOLE, TIP_SEAT, TIP_SEAT + HOLE_DEEP) for (fx, fy), s in hold_at()], 'control: the fingers cut back to 0.55 past their holes', mouth=0.0)
    line('control: a finger cut into its hole\'s wall reads broken', bool(bad))
    ctl = box(extra=rect(PX - 8, PX + 8, PY + 2.4, PY + 9, 0, 100), path=os.path.join(config.TWIN_OUT, 'pi_through_ctl.stl'))   # cut on the mesh, as the box is made
    bad = mwalls(MF_OF[os.path.join(config.TWIN_OUT, 'pi_through_ctl.stl')], [(PX, PY, PC.PILOT, RIM_Z - PILOT_DEEP, RIM_Z)], 'control: a post cut back to 0.85 past its pilot', wall=1.4)
    line('control: a cut into a pilot\'s wall reads broken', bool(bad))
    good, _ = MF.read(A['strip'], dict(box=A['box'], pi=A['pi'], top=A['top'], floor_screws=A['fscrews'], nuts=A['nuts']), 'pi through', allow_under=('floor_screws', 'nuts'))
    line('drops onto the real floor; only the nuts and screw tails under it', good)
    print('  the box is %.1f x %.1f at its posts, %.1f tall with its top' % (L, W + 2 * POST_OUT, RIM_Z + TOP_T - FLOOR))
    return ok


def tips_print():
    """four tips lying on their side (the clip's way: the nozzle draws the blade's outline), 12 apart"""
    t = tip_local().rotate((0, 0, 0), (1, 0, 0), 90)
    return PC.union(t.translate((0, i * 12.0, 0)) for i in range(4))


def export(A):
    for k, w in (('pi_box_through', A['box']), ('pi_top_through', A['top_printed'].rotate((0, 0, 0), (1, 0, 0), 180)),
                 ('pi_top_hold', A['top'].rotate((0, 0, 0), (1, 0, 0), 180)), ('pi_hold_tips', tips_print())):
        w = w.translate((0, 0, -w.val().BoundingBox().zmin))
        p = os.path.join(PB.PRINT, k + '.stl'); write_stl(w.val().wrapped, p, lin=0.02, ang=0.2)
        bad = OH.report(p, quiet=True)
        print('  %-15s %s\n    overhangs: %s' % (k, health(p)[1], '; '.join('z %.1f at (%.0f, %.0f) %.1f mm2' % (o['z'], o['xy'][0], o['xy'][1], o['hang']) for o in bad) or 'none'))


def page(A):
    half = rect(-200, 200, -200, 0, -50, 200)
    COL = dict(strip=0x8fa3b8, box=0xe0b35c, pi=0x2f8a58, hat=0x6a9fd8, cam=0xd98c3a, plugs=0x3a3d43, heads=0x8a8d93, top=0x5fb3a1, fscrews=0x55585e, nuts=0x8a8d93, tscrews=0x55585e,
               hat_heads=0xb0b4b8, tips=0xd9604a)
    NAME = dict(strip='Floor (a piece of the real one)', box='Pi box (your tested base + posts + plate)', pi='Your Pi 5 (model)', hat='HAT board and Hailo card (your 10 to the screws, your 25 to the card)', cam='Camera cable (new slot; drawn 12 wide)',
                plugs='Dupont plugs (to your 55)', heads='HAT screw heads in the ring bores', top='Top, with four fingers (new)', fscrews='4 floor screws, M3 x 8', nuts='4 nuts under the floor', tscrews='4 top screws, M3 x 10, sunk',
                hat_heads='HAT corner screws (your 10 under the rim)', tips='TPU tips, blades drawn free (new)')
    items = []
    for k in ('strip', 'box', 'pi', 'heads', 'hat', 'hat_heads', 'cam', 'plugs', 'fscrews', 'nuts', 'tips', 'top', 'tscrews'):
        for cut, w in (((True, A[k].cut(half)), (False, A[k])) if k in ('box', 'top') else ((None, A[k]),)):
            V, F = mesh_of(w, 0.05)
            items.append(dict(k=k, name=NAME[k], color=COL[k], cut=cut, v=base64.b64encode(V.tobytes()).decode(), f=base64.b64encode(F.tobytes()).decode()))
    meta = dict(info={}, long=L, wide=W + 2 * POST_OUT, tall=RIM_Z + TOP_T - FLOOR)
    html = open(os.path.join(HERE, 'pi_through_view_template.html'), encoding='utf-8').read().replace('/*DATA*/', 'window.PARTS=' + json.dumps(items) + ';window.META=' + json.dumps(meta) + ';')
    p = os.path.join(config.TWIN_OUT, 'pi_through_view.html'); open(p, 'w', encoding='utf-8').write(html)
    print('wrote %s (%.1f MB)' % (p, len(html) / 1e6))


if __name__ == '__main__':
    A = build()
    good = check(A)
    export(A)
    page(A)
    print('checks:', 'all pass' if good else 'SOMETHING FAILED')
    sys.exit(0 if good else 1)
