"""The BNO085 IMU holder, two ways to pick from: a box with a screwed top, or an open cradle (2026-11-22, a draft).

Zach, 2026-11-22: the boxes for the parts on hand, on the pack box's pattern; heat vents on every box; the tops' screws into plastic.
The IMU is his Adafruit BNO085 (product 4754), measured 2026-11-20 (process/checks/measures/imu.csv); its model is Adafruit's STEP
(reference/downloads/bno085_4754), which he OK'd against his caliper.

What carries over from the settled boxes (esc_through.py, today):
  floor      the box floor 3.7, held by M3 x 8 dropped in from inside through 6.4 x 1.9 head pockets into nuts under the floor
             ("wont budge", 11-15), through the box's own peg spots
  top        M3 x 10 into 3.1 pilots 11 deep in end blocks, heads sunk 1.9 into the 3.0 top (esc_through's TOP_CB, TOP_SCREW, end blocks)
  fit        part_boxes' 0.25 a side round the board
What's new, and why:
  the board is screwed, not boxed. An IMU measures motion, so it can't rattle: 0.25 a side of slide is 0.25 mm of knock. Its own four
             2.5 holes take M2 x 6 button heads (his kit, 11-21) down into 2.1 pilots (the screw plate's tested M2 tap) in four corner
             pads that stand it 2.5 over the box floor, clear of its 1.25 solder stubs
  two floor screws, no pegs. The box is too short to reach a third grid spot, and the two spots it covers, x 0 on both rows, take
             the screws: nothing is left to peg. Only the screws' clamp locates it
  mouth up. With no pegs under it, the box's bottom is flat: printed on it, nothing hangs (the head pockets open upward, the pilots
             are blind from the top). The settled boxes print mouth down only because their pegs point down
  the jumpers leave through the top. Two slots over the header rows let the Dupont plugs stand up through the top, so the top's
             height never hangs on the plugs' (guessed) 14
  vents: none fit. The box's wall between its floor and the top's lead-in is 3.4 tall; a diamond needs 7 plus 2.5 under it. The two
             jumper slots are the air path (the BNO085 draws about 0.05 W)

The requirement. The board stays fixed to the robot, with no play, through drops and a kick, upright and upside down; the jumpers stay on
their pins and their wires leave straight up; the board comes out with a driver. What would kill it: an M2 pilot strips (PLA threads loosen
with reuse, L29); a jumper is pulled off by its wire; a corner pad meets a solder stub and the board rocks; the box slides on its floor.

    python builds/twin/imu_through.py [slice]

Frame: the board's centre at x = y = 0, its header rows along x at y = +-8.89, z up from the floor's underside. * = picked.
"""
import base64, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import numpy as np
import cadquery as cq
import config
from export import write_stl, health
from peg_test import rect, cyl, vol, FLOOR, PITCH, mesh_of
import part_boxes as BX
import pack_corners as PC
import pack_stack as PS
import pack_through as T
import esc_through as ET
import hole_walls as HW
import modular_floor as MF
import overhangs as OH

STEP = os.path.join(config.REPO, 'reference', 'downloads', 'bno085_4754', 'bno085.step')
BRD = (25.4, 22.86, 1.57)                     # Adafruit's model, his remeasure OK'd 11-20: along the rows, across, thick
ROW_Y = 8.89                                  # the header rows, off the centre (the model: y 2.54 and 20.32 of 22.86)
PIN_X = [-6.35, -3.81, -1.27, 1.27, 3.81, 6.35]
HOLES = [(sx * 10.16, sy * 8.89) for sx in (-1, 1) for sy in (-1, 1)]   # 20.32 x 17.78, in line with the rows
QT_X, QT_Y, QT_UP = (7.68, 12.64), 3.0, 4.53 - BRD[2]   # the STEMMA QT plugs at each x end: 2.96 over the top face (his OK'd model)
PIN_UP, STUB = 9.0, 1.25                      # his caliper (sheet D, E): pins over the top face, solder stubs under the bottom face
STUB_D = 2.1                                  # his caliper 2026-11-22 (sheet M-A, the widest stub): the pads keep 0.26 of clearance (1.8 was the guess)
HDR = 2.5                                     # * guess: the header's plastic (part_boxes.PLUG_SEAT)
HOUSE, HOUSE_W = BX.PLUG, 2.54                # * guess: a Dupont housing, 14 tall (part_boxes.PLUG), 2.54 square
SLOT_SIDE = 0.4                               # * the jumper slots' room round a row of housings, a side

FIT = BX.FIT                                  # 0.25 a side round the board (tested on the ESC's thickness, 11-10)
A_, B_ = BRD[0] + 2 * FIT, BRD[1] + 2 * FIT   # 25.9 x 23.36
OX, OY = A_ / 2 + BX.T_W, B_ / 2 + BX.T_W     # 14.95, 13.68
LIP, CB_D, CB_DEEP = T.LIP, T.CB_D, T.CB_DEEP
BOT = LIP + CB_DEEP                           # 3.7
FT = FLOOR + BOT                              # 6.3: the box floor's top
SO = 2.5                                      # * the corner pads over the box floor: the 1.25 stubs and 1.25 of air
BRD_Z0 = FT + SO                              # 8.8: the board's underside
BRD_Z1 = BRD_Z0 + BRD[2]                      # 10.37
ROOM = 1.0                                    # * air between the QT plugs' tops and the top's ring
TOP_Z0 = BRD_Z1 + QT_UP + ROOM + BX.PLUG_DEEP # 15.83
RIM = TOP_Z0 - FLOOR                          # 13.23 over the floor's top (the ESC box: 40.7)
SCREWS = [(0.0, -7.5), (0.0, 7.5)]            # the two grid spots under the board: both take screws
FLOOR_L = T.FLOOR_L                           # M3 x 8
TOP_CB, TOP_SCREW = ET.TOP_CB, ET.TOP_SCREW   # 1.9, M3 x 10
PX = A_ / 2 + PC.PILOT / 2 + 1.4 + 0.05       # 15.95: the top's pilots as close to the board as their 1.4 of wall allows
END_X = PX + CB_D / 2 + 1.0 + 0.05            # 20.2: the box's ends, so the top's pocket keeps 1.0 of wall
PY = OY - CB_D / 2 - 1.0 - 0.05               # 9.43
M2_TAP, M2_PASS = 2.1, 2.5                    # the screw plate's tested M2 fits (print-on-k2 section 5): tap 2.1, pass 2.5
M2_L = 6.0                                    # * his M2 x 6: 4.43 of thread under the board; an M2 x 8 would run past the pilot
M2_HEAD = (3.5, 1.1)                          # ISO 7380 M2 button head; not calipered
M2_SHANK = 2.0
PAD_R = M2_TAP / 2 + 1.4 + 0.05               # 2.5: a corner pad's round inner end, 1.4 of wall round the pilot
M2_DEEP = 5.0                                 # * the pilot's depth from the pad's top: 0.57 past the screw's tip, 1.2 of floor under it
C_RIM = BRD_Z1                                # the cradle's walls stop at the board's top face: the QT plugs stay usable
DX = 75.0                                     # the cradle beside the box on the page


# ---------------------------------------------------------------- the IMU, as his OK'd model and his caliper

def imu_step():
    """Adafruit's model, centred, its underside at BRD_Z0: the board (with its holes) and every part on it"""
    s = cq.importers.importStep(STEP)
    sol = [v.translate(cq.Vector(-BRD[0] / 2, -BRD[1] / 2, BRD_Z0)) for v in s.solids().vals()]
    return sol


def W(shape):
    return cq.Workplane('XY').newObject([shape])


def stubs(dz=0.0):
    return PC.union(cyl(STUB_D, BRD_Z0 - STUB + dz, BRD_Z0 + 0.01 + dz, x, s * ROW_Y) for x in PIN_X for s in (-1, 1))


def headers():
    return PC.union(rect(-7.62, 7.62, s * ROW_Y - 1.27, s * ROW_Y + 1.27, BRD_Z1, BRD_Z1 + HDR) for s in (-1, 1))


def housings(dy=0.0):
    z0 = BRD_Z1 + HDR
    return PC.union(rect(-3 * HOUSE_W, 3 * HOUSE_W, s * ROW_Y - HOUSE_W / 2 + dy, s * ROW_Y + HOUSE_W / 2 + dy, z0, z0 + HOUSE) for s in (-1, 1))


def pins():
    return PC.union(rect(x - 0.32, x + 0.32, s * ROW_Y - 0.32, s * ROW_Y + 0.32, BRD_Z1, BRD_Z1 + PIN_UP) for x in PIN_X for s in (-1, 1))


def m2(x, y, z_head, L=M2_L, d=M2_SHANK):
    return cyl(d, z_head - L, z_head, x, y).union(cyl(M2_HEAD[0], z_head, z_head + M2_HEAD[1], x, y))


# ---------------------------------------------------------------- the shared base: box floor, corner pads, M2 pilots, floor screws

def pads(z0, z1):
    """a pad under each board corner: from the walls in to a round end PAD_R round the hole"""
    F = None
    for hx, hy in HOLES:
        sx, sy = np.sign(hx), np.sign(hy)
        p = cyl(2 * PAD_R, z0, z1, hx, hy)
        p = p.union(rect(*sorted((hx, sx * (A_ / 2 + 0.5))), *sorted((hy - sy * PAD_R, sy * (B_ / 2 + 0.5))), z0, z1))
        p = p.union(rect(*sorted((hx - sx * PAD_R, sx * (A_ / 2 + 0.5))), *sorted((hy, sy * (B_ / 2 + 0.5))), z0, z1))
        F = p if F is None else F.union(p)
    return F


def base(F, z1, m2_deep=M2_DEEP, so=SO):
    """open the inside down to the box floor, add the pads and their pilots, sink the floor screws"""
    F = F.cut(rect(-A_ / 2, A_ / 2, -B_ / 2, B_ / 2, FT, z1 + 1))
    F = F.cut(cq.Workplane('XY').workplane(offset=z1 - BX.LEAD).rect(A_, B_).workplane(offset=BX.LEAD + 0.01)
              .rect(A_ + 2 * BX.LEAD + 0.02, B_ + 2 * BX.LEAD + 0.02).loft())
    F = F.union(pads(FT - 0.5, FT + so))
    for x, y in HOLES:
        F = F.cut(cyl(M2_TAP, FT + so - m2_deep, FT + so + 1.0, x, y))
    seat = FLOOR + LIP
    for x, y in SCREWS:
        F = F.cut(cyl(CB_D, seat, FT + 1.0, x, y)).cut(cyl(T.CLEAR, FLOOR - 1.0, seat + 0.5, x, y))
    return F


# ---------------------------------------------------------------- variant 1: the box with its screwed top

def end_blocks(z0, z1):
    F = None
    for s in (-1, 1):
        b = rect(*sorted((s * (A_ / 2 + 0.5), s * END_X)), -OY, OY, z0, z1).edges('|Z and %sX' % ('>' if s > 0 else '<')).fillet(1.0)
        F = b if F is None else F.union(b)
    return F


def corners():
    return [(sx * PX, sy * PY) for sx in (-1, 1) for sy in (-1, 1)]


def box(so=SO):
    z0, z1 = FLOOR, FLOOR + RIM
    F = BX.outer(OX, OY, z0, z1).union(end_blocks(z0, z1))
    F = base(F, z1, so=so)
    for x, y in corners():
        F = F.cut(cyl(PC.PILOT, z1 - PC.PILOT_DEEP, z1 + 1.0, x, y))
    return F


def slots():
    """over each header row, through the top and its ring: the Dupont plugs stand up through these"""
    hx, hy = 3 * HOUSE_W + SLOT_SIDE, HOUSE_W / 2 + SLOT_SIDE
    return PC.union(rect(-hx, hx, s * ROW_Y - hy, s * ROW_Y + hy, TOP_Z0 - BX.PLUG_DEEP - 1.0, TOP_Z0 + BX.LID_T + 1.0) for s in (-1, 1))


def top():
    Tp = BX.top_piece(A_, B_, RIM, holes=(), pads=())
    z0, z1 = TOP_Z0, TOP_Z0 + BX.LID_T
    Tp = Tp.union(end_blocks(z0, z1))
    for x, y in corners():
        Tp = Tp.cut(cyl(T.CLEAR, z0 - 1.0, z1 + 1.0, x, y)).cut(cyl(CB_D, z1 - TOP_CB, z1 + 1.0, x, y))
    return Tp.cut(slots())


# ---------------------------------------------------------------- variant 2: the open cradle

def cradle(so=SO):
    z0, z1 = FLOOR, C_RIM
    return base(BX.outer(OX, OY, z0, z1), z1, so=so)


def strip(hx, hy):
    """a piece of the real floor: 2.6, 5.1 holes on the grid, nothing else (K52)"""
    F = rect(-hx, hx, -hy, hy, 0.0, FLOOR).edges('|Z').fillet(3.0)
    ox, oy = MF.lattice()
    for i in range(-4, 5):
        for j in range(-3, 3):
            x, y = ox + i * PITCH, oy + j * PITCH
            if abs(x) + BX.HOLE / 2 + 1.5 < hx and abs(y) + BX.HOLE / 2 + 1.5 < hy:
                F = BX.through(F, x, y, 0.0, FLOOR)
    return F


def build():
    sol = imu_step()
    common = dict(imu=W(cq.Compound.makeCompound(sol)), stubs=stubs(), headers=headers(), housings=housings(), pins=pins(),
                  m2=PC.union(m2(x, y, BRD_Z1) for x, y in HOLES),
                  fscrews=PC.union(PC.screw(x, y, FLOOR + LIP, FLOOR_L) for x, y in SCREWS), nuts=PC.union(PC.nut(x, y) for x, y in SCREWS))
    A = dict(common, strip=strip(END_X + 6.0, OY + 6.0), box=box(), top=top(),
             tscrews=PC.union(PC.screw(x, y, TOP_Z0 + BX.LID_T - TOP_CB, TOP_SCREW) for x, y in corners()))
    B = dict(common, strip=strip(OX + 6.0, OY + 6.0), cradle=cradle())
    A['_sol'] = B['_sol'] = sol
    return A, B


# ---------------------------------------------------------------- checks

def check(A, B):
    ok = True

    def line(what, good, got=''):
        nonlocal ok
        ok &= bool(good)
        print('  %-86s %s %s' % (what, got, 'ok' if good else 'FAIL'))
    print('--- seated: the box (variant 1)')
    for a, b in (('strip', 'box'), ('box', 'imu'), ('box', 'stubs'), ('box', 'headers'), ('box', 'housings'), ('box', 'top'), ('top', 'imu'),
                 ('top', 'headers'), ('top', 'housings'), ('top', 'pins'), ('top', 'm2'), ('tscrews', 'top'), ('tscrews', 'imu'), ('tscrews', 'housings'),
                 ('fscrews', 'box'), ('fscrews', 'strip'), ('fscrews', 'imu'), ('fscrews', 'stubs'), ('nuts', 'strip'), ('m2', 'imu'), ('m2', 'headers'), ('m2', 'housings')):
        v = vol(A[a], A[b]); line('the %s clears the %s' % (a, b), v < 1e-3, '%.3f mm3' % v)
    print('--- seated: the cradle (variant 2)')
    for a, b in (('strip', 'cradle'), ('cradle', 'imu'), ('cradle', 'stubs'), ('cradle', 'housings'), ('fscrews', 'cradle'), ('fscrews', 'strip'),
                 ('nuts', 'strip'), ('m2', 'imu')):
        v = vol(B[a], B[b]); line('the %s clears the %s' % (a, b), v < 1e-3, '%.3f mm3' % v)
    print('--- controls')
    big = rect(-BRD[0] / 2 - 0.3, BRD[0] / 2 + 0.3, -BRD[1] / 2 - 0.3, BRD[1] / 2 + 0.3, BRD_Z0, BRD_Z1)
    for k, P in (('box', A['box']), ('cradle', B['cradle'])):
        v = vol(P, big); line('control: a board 0.3 bigger each side meets the %s\'s walls' % k, v > 1, '%.1f mm3' % v)
    v = vol(box(so=SO - 1.3), A['stubs'].translate((0, 0, -1.3))); line('control: pads 1.3 lower put the stubs into the box floor', v > 1e-2, '%.2f mm3' % v)
    v = vol(A['top'], housings(dy=1.0)); line('control: the plugs 1.0 off their rows meet the top\'s slot', v > 1, '%.1f mm3' % v)
    v = vol(A['box'], PC.union(m2(x, y, BRD_Z1, L=8.0, d=M2_TAP - 0.01) for x, y in HOLES))
    line('control: an M2 x 8 runs past its pilot\'s end into the box', v > 1e-2, '%.2f mm3' % v)
    v = vol(A['box'], PC.union(m2(x, y, BRD_Z1, d=M2_TAP - 0.01) for x, y in HOLES))
    line('the M2 x 6 lies wholly in its pilot (shank drawn 2.09)', v < 1e-3, '%.3f mm3' % v)
    v = vol(A['stubs'], PC.union(PC.screw(x, y, FLOOR + LIP + BOT + 0.5, FLOOR_L) for x, y in SCREWS))
    line('control: floor screws left standing on the box floor\'s top meet the stubs', v > 1e-2, '%.2f mm3' % v)
    print('--- the gaps that rest on guesses')
    g = abs(HOLES[0][0]) - PAD_R - (PIN_X[-1] + STUB_D / 2)
    line('a corner pad to the nearest solder stub (stub drawn %.1f across, a guess): %.2f' % (STUB_D, g), g > 0.2)
    g = abs(HOLES[0][0]) - M2_HEAD[0] / 2 - 3 * HOUSE_W
    line('an M2 head to the end plug of its row: %.2f (head ISO 7380, not calipered)' % g, g > 0.3)
    g = TOP_Z0 - BX.PLUG_DEEP - (BRD_Z1 + QT_UP)
    line('the top\'s ring over the QT plugs: %.2f' % g, abs(g - ROOM) < 1e-9)
    g = TOP_Z0 + BX.LID_T - (BRD_Z1 + HDR)
    print('  the plugs stand out of the top if taller than %.1f (drawn 14, a guess); shorter, their wires still leave by the %.1f-wide slots' % (g, HOUSE_W + 2 * SLOT_SIDE))
    print('--- the screws')
    tail = FLOOR_L - LIP - FLOOR - PC.NUT_H
    line('floor: M3 x 8 through 1.8 and the 2.6 floor, the nut full, %.1f past it' % tail, tail >= 0.5)
    line('floor screw heads %.2f under the box floor\'s top, %.2f under the board\'s stubs' % (BOT - LIP - PC.HEAD_H, BRD_Z0 - STUB - (FT - 0.25)), BOT - LIP - PC.HEAD_H >= 0.2)
    thread = TOP_SCREW - (BX.LID_T - TOP_CB)
    line('top: M3 x 10 sunk %.1f, %.1f of thread in the %.1f pilot (the pack top\'s 9.0)' % (TOP_CB, thread, PC.PILOT_DEEP), 8.0 <= thread <= PC.PILOT_DEEP - 0.5)
    m2t = M2_L - BRD[2]
    line('board: M2 x 6 through the 1.57 board (2.5 holes), %.2f of thread in the 2.1 pilot (tested through 6)' % m2t, 3.0 <= m2t <= M2_DEEP - 0.3)
    line('the M2 pilot ends %.2f over the box\'s underside' % (FT + SO - M2_DEEP - FLOOR), FT + SO - M2_DEEP - FLOOR >= 1.0)
    print('  a hex key reaches each floor screw straight down the empty box, and each M2 head straight down before the jumpers go on')
    print('--- hole walls (K49)')
    z1 = FLOOR + RIM
    for k, P in (('box', A['box']), ('cradle', B['cradle'])):
        ok &= not HW.walls(P, [(x, y, M2_TAP, FT + SO - M2_DEEP, FT + SO) for x, y in HOLES], '%s: the pads\' 2.1 M2 pilots (1.4 of wall)' % k, wall=1.4, mouth=0.0)
        ok &= not HW.walls(P, [(x, y, CB_D, FLOOR + LIP, FT) for x, y in SCREWS], '%s: the head pockets' % k, mouth=0.0)
        ok &= not HW.walls(P, [(x, y, T.CLEAR, FLOOR, FLOOR + LIP) for x, y in SCREWS], '%s: the 3.5 holes under them' % k, mouth=0.0)
    ok &= not HW.walls(A['box'], [(x, y, PC.PILOT, z1 - PC.PILOT_DEEP, z1) for x, y in corners()], 'box: the end blocks\' 3.1 pilots (1.4 of wall)', wall=1.4, mouth=0.0)
    ok &= not HW.walls(A['top'], [(x, y, T.CLEAR, TOP_Z0, TOP_Z0 + BX.LID_T - TOP_CB) for x, y in corners()], 'top: the corner screw holes', mouth=0.0)
    ok &= not HW.walls(A['top'], [(x, y, CB_D, TOP_Z0 + BX.LID_T - TOP_CB, TOP_Z0 + BX.LID_T) for x, y in corners()], 'top: the head pockets', mouth=0.0)
    for k, P in (('box', A), ('cradle', B)):
        ok &= not HW.walls(P['strip'], [(x, y, BX.HOLE, 0.0, FLOOR) for x, y in SCREWS], 'strip under the %s: the 5.1 holes it screws through' % k)
    bad = HW.walls(A['box'].cut(rect(PX + 2.4, PX + 6, -OY - 1, OY + 1, 0, 100)), [(PX, PY, PC.PILOT, z1 - PC.PILOT_DEEP, z1)], 'control: an end cut back to 0.85 past its pilot', wall=1.4, mouth=0.0)
    line('control: a cut into a top pilot\'s wall reads broken', bool(bad))
    hx, hy = HOLES[3]
    bad = HW.walls(B['cradle'].cut(rect(hx - PAD_R - 1, hx - 1.9, hy - 4, hy + 4, FT - 0.4, FT + SO + 1)), [(hx, hy, M2_TAP, FT + SO - M2_DEEP, FT + SO)],
                   'control: a pad trimmed to 0.85 past its M2 pilot', wall=1.4, mouth=0.0)
    line('control: a cut into an M2 pilot\'s wall reads broken', bool(bad))
    print('--- the jumpers leave straight up')
    up = PC.union(rect(-3 * HOUSE_W + 0.1, 3 * HOUSE_W - 0.1, s * ROW_Y - HOUSE_W / 2 + 0.1, s * ROW_Y + HOUSE_W / 2 - 0.1, BRD_Z1 + HDR, BRD_Z1 + 60) for s in (-1, 1))
    v = vol(A['box'].union(A['top']).union(A['tscrews']), up); line('open: straight up off both rows, through the top\'s slots', v < 1e-3, '%.3f mm3' % v)
    v = vol(BX.top_piece(A_, B_, RIM, holes=(), pads=()), up); line('control: a top with no slots closes them', v > 1, '%.0f mm3' % v)
    v = vol(B['cradle'], up); line('open: straight up off the cradle (nothing over it)', v < 1e-3, '%.3f mm3' % v)
    print('--- heat vents (the vented pack box diamonds, 7 across, 2.5 off the floor, 3 under the lead-in)')
    lo, hi = FT + ET.V_EDGE, FLOOR + RIM - BX.LEAD - 3.0
    print('  the box: %.1f of wall between them, a diamond needs %.1f: none fit. Air: the two slots, %.0f mm2 open; the cradle is open' %
          (hi - lo, ET.VD, 2 * (6 * HOUSE_W + 2 * SLOT_SIDE) * (HOUSE_W + 2 * SLOT_SIDE)))
    line('no diamond fits the box\'s wall (if one did, it should be cut)', hi - lo < ET.VD)
    print('--- printed mouth up: nothing hangs')
    for k, P in (('box', A['box']), ('cradle', B['cradle'])):
        p = flat_stl(P, 'imu_%s_up_ctl' % k)
        n = len([o for o in OH.patches(p) if o['kind'] == 'overhang'])
        line('the %s on its flat bottom: overhangs' % k, n == 0, '%d' % n)
    p = flat_stl(A['box'].rotate((0, 0, 0), (1, 0, 0), 180), 'imu_box_down_ctl')
    n = len([o for o in OH.patches(p) if o['kind'] == 'overhang'])
    line('control: the same box mouth down reads its pockets and pads hanging', n > 0, '%d overhangs' % n)
    print('--- the modular floor (K52)')
    good, _ = MF.read(A['strip'], dict(box=A['box'], imu=A['imu'], top=A['top'], floor_screws=A['fscrews'], nuts=A['nuts'], m2=A['m2']), 'imu box',
                      allow_under=('floor_screws', 'nuts'))
    line('the box drops onto the real floor; only the nuts and screw tails under it', good)
    good, _ = MF.read(B['strip'], dict(cradle=B['cradle'], imu=B['imu'], floor_screws=B['fscrews'], nuts=B['nuts'], m2=B['m2']), 'imu cradle',
                      allow_under=('floor_screws', 'nuts'))
    line('the cradle drops onto the real floor; only the nuts and screw tails under it', good)
    print('  the box: %.1f x %.1f, %.1f tall with its top. The cradle: %.1f x %.1f x %.1f' % (2 * END_X, 2 * OY, RIM + BX.LID_T, 2 * OX, 2 * OY, C_RIM - FLOOR))
    return ok


def flat_stl(w, name):
    p = os.path.join(config.TWIN_OUT, name + '.stl')
    write_stl(w.translate((0, 0, -w.val().BoundingBox().zmin)).val().wrapped, p)
    return p


# ---------------------------------------------------------------- hand-off

def printed(A, B):
    return dict(imu_box_through=A['box'], imu_top_through=A['top'].rotate((0, 0, 0), (1, 0, 0), 180), imu_cradle=B['cradle'])   # box and cradle on their bottoms, top plate down


def export(A, B):
    good, paths = True, {}
    for k, w in printed(A, B).items():
        w = w.translate((0, 0, -w.val().BoundingBox().zmin))
        p = os.path.join(BX.PRINT, '%s.stl' % k)
        write_stl(w.val().wrapped, p, lin=0.02, ang=0.2)
        h_ok, msg = health(p)
        good &= bool(h_ok)
        bad = OH.report(p, quiet=True)
        b = w.val().BoundingBox()
        print('  %-18s %6.1f x %5.1f x %5.1f  %s %s' % (k, b.xlen, b.ylen, b.zlen, 'ok ' if h_ok else 'BAD', msg))
        print('    overhangs: %s' % ('none' if not bad else '; '.join('z %.1f at (%.0f, %.0f) %.1f mm2' % (o['z'], o['xy'][0], o['xy'][1], o['hang']) for o in bad)))
        paths[k] = p
    return good, paths


def slice_one(stls, name):
    r = subprocess.run([sys.executable, os.path.join(config.REPO, 'tools', 'orca.py'), *stls, '--draft',
                        '--set', 'enable_support=1', '--set', 'support_on_build_plate_only=1',
                        '--set', 'brim_type=outer_only', *PS.GRIP, '--name', name], capture_output=True, text=True)
    print(r.stdout.strip()[-500:] or r.stderr[-800:])
    m = re.search(r'^\s+(.+?), ([\d.]+) g,', r.stdout, re.M)
    return dict(time=m.group(1).strip(), g=float(m.group(2))) if m else {}


def slice_all(paths):
    return dict(box=slice_one([paths['imu_box_through'], paths['imu_top_through']], 'imu_box_through'),
                cradle=slice_one([paths['imu_cradle']], 'imu_cradle'))


def page(A, B, info):
    half = rect(-300, 300, -200, 0, -50, 200)          # cut away the -y half of the box, top and cradle, so the board on its pads shows
    COL = dict(strip=0x8fa3b8, box=0xe0b35c, top=0x5fb3a1, cradle=0xe0b35c, fscrews=0x55585e, nuts=0x8a8d93, tscrews=0x55585e, m2=0x2f3236,
               headers=0x26282b, housings=0x1d1f22, pins=0xc9a227, stubs=0xb9bcc0)
    NAME = dict(strip='Floor (a piece of the real one)', box='Box', top='Top', cradle='Cradle', fscrews='Floor screws, M3 x 8', nuts='Nuts under the floor',
                tscrews='Top screws, M3 x 10, sunk', m2='Board screws, M2 x 6', headers='Header plastic (2.5, a guess)',
                housings='Jumper plugs (drawn 14 tall, a guess)', pins='Header pins (your 9)', stubs='Solder stubs (your 1.25)', imu='Your BNO085 (Adafruit model)')
    items = []

    def add(k, w, cut, dx):
        V, F = mesh_of(w.translate((dx, 0, 0)), 0.03)
        items.append(dict(k=k, name=NAME[k], color=COL[k], cut=cut, v=base64.b64encode(V.tobytes()).decode(), f=base64.b64encode(F.tobytes()).decode()))
    for S, dx, keys in ((A, 0.0, ('strip', 'box', 'top', 'fscrews', 'nuts', 'tscrews', 'm2', 'headers', 'housings', 'pins', 'stubs')),
                        (B, DX, ('strip', 'cradle', 'fscrews', 'nuts', 'm2', 'headers', 'housings', 'pins', 'stubs'))):
        for k in keys:
            if k in ('box', 'top', 'cradle'):
                add(k, S[k].cut(half), True, dx); add(k, S[k], False, dx)
            else:
                add(k, S[k], None, dx)
        for i, s in enumerate(S['_sol']):
            V, F = s.translate(cq.Vector(dx, 0, 0)).tessellate(0.02, 0.3)
            V = np.array([[v.x, v.y, v.z] for v in V], '<f4'); F = np.array(F, '<u4')
            items.append(dict(k='imu', name=NAME['imu'], color=0x2c4a66 if i == 0 else 0x3a3d43, cut=None, v=base64.b64encode(V.tobytes()).decode(), f=base64.b64encode(F.tobytes()).decode()))
    meta = dict(info=info, box=[2 * END_X, 2 * OY, RIM + BX.LID_T], cradle=[2 * OX, 2 * OY, C_RIM - FLOOR])
    html = open(os.path.join(HERE, 'imu_through_view_template.html'), encoding='utf-8').read().replace('/*DATA*/', 'window.PARTS=' + json.dumps(items) + ';window.META=' + json.dumps(meta) + ';')
    p = os.path.join(config.TWIN_OUT, 'imu_through_view.html')
    open(p, 'w', encoding='utf-8').write(html)
    print('wrote %s (%.1f MB)' % (p, len(html) / 1e6))


if __name__ == '__main__':
    A, B = build()
    good = check(A, B)
    g2, paths = export(A, B); good &= g2
    ip = os.path.join(config.TWIN_OUT, 'imu_through_info.json')
    info = slice_all(paths) if 'slice' in sys.argv[1:] else (json.load(open(ip)) if os.path.exists(ip) else {})
    json.dump(info, open(ip, 'w'))
    if os.path.exists(os.path.join(HERE, 'imu_through_view_template.html')):
        page(A, B, info)
    print('checks:', 'all pass' if good else 'SOMETHING FAILED')
    sys.exit(0 if good else 1)
