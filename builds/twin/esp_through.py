"""The ESP32 box on today's pattern (2026-11-22): his board, measured on the sheet (`process/measure-sheets/2026-11-22-esp32-ina219*`).

Zach, 2026-11-22: "start drawing the esp". His readings: board 54 x 26 x 1.6, the module hanging 1 past one end and the micro-USB 1 past
the other, 19 pins a row, rows 22.86 apart (his "yes" to the standard), the last pin 3 from the USB end, header plastic 2.5, pin tips 8.5
off the board, nothing else on the pin side (E-H 0), the module 3 tall, Dupont housings 11, holes small and right in the corners (his
photo: centres about 1.5 in), so no screws through the board. "No preference" on which way up.

Which way up: PINS UP (module down). Pins down would need the board held by its edges, but the header strips run to within 0.3 of the
long edges, so there's no ledge to hold, and the plugs and wires would need room under the board. Pins up, the board lies on its module
can and USB socket (both about 3 tall), the plugs go on from above and stand up through two slots in the top, and the bare pin side of
the board is free for a hold-down. That was the old box's pick too.

The hold: the walls round the board (0.25 a side); one of his TPU clips, turned along the board, hung from the top between the pin rows,
presses the board's bare face, in 3.0 of room as the ESC box. The box: M3 x 8 through two head pockets of the floor's six spots into nuts,
the middle two locating; the top: four M3 x 10 sunk into end blocks, as the ESC box. The USB end has a window, open at the top, for the
cable (his "larger is better"). Vents: the walls are too short for the diamonds (7 + margins); the top's two plug slots and the USB window
are the air path, and the ESP32 makes little heat.

    python builds/twin/esp_through.py [slice]

Frame: x along the board, the USB end +x; y across; z up from the floor's underside. * = picked.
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
import spring_stack as SS
import pack_corners as PC
import pack_stack as PS
import pack_through as T
import esc_through as ET
import hole_walls as HW
import modular_floor as MF
import overhangs as OH

# his board (sheet E-..)
BL, BW, BT = 54.0, 26.0, 1.6                 # E-A, E-B, E-C
MOD_OUT, USB_OUT = 1.0, 1.0                  # E-D, E-E: past each end
MOD = (25.5, 18.0, 3.0)                      # the WROOM module: 25.5 x 18 (Espressif, a listing), 3 tall (his E-G)
USB = (6.0, 8.0, 3.0)                        # * along x, his E-F 8 across, 3 tall (not measured: as the module)
ROW = 22.86 / 2                              # E-J
PINS, P = 19, 2.54                           # E-K
LAST_PIN = 3.0                               # E-L: from the USB end
STRIP_T, PIN_UP, HOUSE = 2.5, 8.5, 11.0      # E-M, E-N, E-V
X0, X1 = -BL / 2, BL / 2                     # the board; the module end at -x
PIN_X = [X1 - LAST_PIN - i * P for i in range(PINS)]
# the box
FIT = BX.FIT
A_ = BL + MOD_OUT + USB_OUT + 2 * FIT        # 56.5
B_ = BW + 2 * FIT                            # 26.5
OX, OY = A_ / 2 + BX.T_W, B_ / 2 + BX.T_W
CXB = (USB_OUT - MOD_OUT) / 2                # 0: the opening's middle in x, off the board's
LIP, CB_D = T.LIP, T.CB_D
BOT = LIP + T.CB_DEEP                        # 3.7
FLOOR_TOP = FLOOR + BOT
BOARD_LO = FLOOR_TOP + MOD[2]                # the board's module face, on the module can
BOARD_HI = BOARD_LO + BT
ROOM = SS.ROOM                               # 3.0 over the board's pin face, for the clip
TOP_Z0 = BOARD_HI + ROOM
RIM = TOP_Z0 - FLOOR
PLUG_DEEP = 0.4                              # * the top's locating ring: the header strips (2.5) stand within 0.5 of the top
SITES = BX.grid((-15.0, 0.0, 15.0))
SCREWS = [(-15.0, -7.5), (15.0, 7.5)]        # * two, on a diagonal: a 40 g part
PEGS = [s for s in SITES if s not in SCREWS]
PX = A_ / 2 + PC.PILOT / 2 + 1.4 + 0.05
END_X = PX + CB_D / 2 + 1.0 + 0.05
PY = OY - CB_D / 2 - 1.0 - 0.05
USB_WIN = 15.0                               # * the USB window's width (13 to 2026-11-27): most micro-USB plug bodies are 10-12 wide,
                                             # bulky ones about 14; 15 is the most the end blocks' pilots allow (their 1.4 rings)
WIN_13 = 13.0                                # the 11-22 window, for the control
# the plug (2026-11-27). Zach: the micro-USB went in only with the board bent up on its clip (L36); "give it a bit more room ... fit most
# sizes of micro usb sleeve and give a generous slot". The socket sits on the floor, and a plug's body is centred on its socket, so the
# floor under the window is slotted through to the modular floor: a body 14 wide and 10 tall, centred on the socket, now passes.
PLUG_ENV = (14.0, 10.0)                      # * the biggest micro-USB plug body this box takes: width, height (common ones 10-12 x 6.5-8.5)
CLIP_X = 7.5                                 # the clip's prongs, along x, between the rows
SLOT_W = P + 2 * 0.45                        # * the plug slots: a row of housings plus 0.45 a side
# the end stops (2026-11-27): the board was about 2 mm loose along its length (Zach), because the USB socket sits inside the window,
# so nothing stopped that end but the wall 1.25 past the board's edge. Four stops locate the board by its own edge (his caliper 54) at
# both ends, at the walls' 0.25 (the width's fit on this board, "fine", 11-27), whatever the module and socket stick out.
STOP_UP = 1.0                                # * the stops rise from the floor to 1.0 over the board's top face
STOP_Y_USB = USB_WIN / 2                     # beside the window: the socket is 8 across, a plug body up to 14
STOP_Y_MOD = MOD[1] / 2 + 1.5                # * 10.5: 1.5 clear of the module (18, a listing; his photo reads about 18.6)


def corners():
    return [(sx * PX, sy * PY) for sx in (-1, 1) for sy in (-1, 1)]


def end_blocks(z0, z1):
    F = None
    for s in (-1, 1):
        b = rect(*sorted((s * (A_ / 2 + 0.5), s * END_X)), -OY, OY, z0, z1).edges('|Z and %sX' % ('>' if s > 0 else '<')).fillet(1.0)
        F = b if F is None else F.union(b)
    return F


def stops(win=None):
    """four stops on the board's own end edges, 0.25 off them, each overrunning into the end and side walls and the floor"""
    F = None
    for sx, yin in ((1, (win or USB_WIN) / 2), (-1, STOP_Y_MOD)):
        for sy in (-1, 1):
            s = rect(*sorted((sx * (BL / 2 + FIT), sx * (A_ / 2 + 0.5))), *sorted((sy * yin, sy * (B_ / 2 + 0.5))), FLOOR_TOP - 0.5, BOARD_HI + STOP_UP)
            F = s if F is None else F.union(s)
    return F


def box(with_stops=True, win=None, floor_slot=True):
    win = win or USB_WIN
    z0, z1 = FLOOR, FLOOR + RIM
    F = BX.outer(OX, OY, z0, z1).union(end_blocks(z0, z1))
    F = F.cut(rect(-A_ / 2, A_ / 2, -B_ / 2, B_ / 2, FLOOR_TOP, z1 + 1))
    F = F.cut(rect(A_ / 2 - 0.5, END_X + 1, -win / 2, win / 2, FLOOR_TOP, z1 + 1))
    if with_stops:
        F = F.union(stops(win)).clean()
    if floor_slot:
        F = F.cut(rect(X1 + USB_OUT - 0.3, END_X + 1, -win / 2, win / 2, z0 - 1, FLOOR_TOP + 1))     # the plug's body passes below the socket
    for x, y in corners():
        F = F.cut(cyl(PC.PILOT, z1 - PC.PILOT_DEEP, z1 + 1.0, x, y))
    for x, y in PEGS:
        F = F.union(SS.peg(SS.LOC, x, y, z0))
    for x, y in SCREWS:
        F = F.cut(cyl(CB_D, z0 + LIP, FLOOR_TOP + 1.0, x, y)).cut(cyl(T.CLEAR, z0 - 1.0, z0 + LIP + 0.5, x, y))
    return F


def top():
    z0, z1 = TOP_Z0, TOP_Z0 + BX.LID_T
    Tp = BX.top_piece(A_, B_, RIM, [(CLIP_X, 0.0), (-CLIP_X, 0.0)], plug_deep=PLUG_DEEP).union(end_blocks(z0, z1))
    for s in (-1, 1):
        Tp = Tp.cut(rect(min(PIN_X) - P / 2 - 0.45, max(PIN_X) + P / 2 + 0.45, *sorted((s * (ROW - SLOT_W / 2), s * (ROW + SLOT_W / 2))), z0 - 2, z1 + 1))
    Tp = Tp.cut(rect(A_ / 2 - 0.5, END_X + 1, -USB_WIN / 2, USB_WIN / 2, z0 - 2, z0 + 0.6))      # the ring stays out of the USB window
    for x, y in corners():
        Tp = Tp.cut(cyl(T.CLEAR, z0 - 1.0, z1 + 1.0, x, y)).cut(cyl(CB_D, z1 - ET.TOP_CB, z1 + 1.0, x, y))
    return Tp


def board():
    """his board, pins up: the module and USB under it, the header strips, pins and plugs over it"""
    b = rect(X0, X1, -BW / 2, BW / 2, BOARD_LO, BOARD_HI)
    mod = rect(X0 - MOD_OUT, X0 - MOD_OUT + MOD[0], -MOD[1] / 2, MOD[1] / 2, FLOOR_TOP, BOARD_LO)
    usb = rect(X1 + USB_OUT - USB[0], X1 + USB_OUT, -USB[1] / 2, USB[1] / 2, FLOOR_TOP, BOARD_LO)
    strips = PC.union(rect(min(PIN_X) - P / 2, max(PIN_X) + P / 2, s * ROW - P / 2, s * ROW + P / 2, BOARD_HI, BOARD_HI + STRIP_T) for s in (-1, 1))
    plugs = PC.union(rect(min(PIN_X) - P / 2, max(PIN_X) + P / 2, s * ROW - P / 2, s * ROW + P / 2, BOARD_HI + STRIP_T, BOARD_HI + STRIP_T + HOUSE) for s in (-1, 1))
    return b, mod, usb, strips, plugs


def clip():
    return SS.clip().rotate((0, 0, 0), (0, 1, 0), 180).rotate((0, 0, 0), (0, 0, 1), 90).translate((0, 0, TOP_Z0))


def clip_today():
    body = rect(-SS.CLIP_L / 2, SS.CLIP_L / 2, -SS.CLIP_D / 2, SS.CLIP_D / 2, TOP_Z0 - ET.CLIP_BODY, TOP_Z0)
    tips = rect(-3.0, 3.0, -SS.CLIP_D / 2, SS.CLIP_D / 2, TOP_Z0 - ET.CLIP_FREE, TOP_Z0 - ET.CLIP_BODY)
    return body, tips


def strip():
    hx, hy = END_X + 6.0, OY + 8.0
    F = rect(-hx, hx, -hy, hy, 0.0, FLOOR).edges('|Z').fillet(3.0)
    ox, oy = MF.lattice()
    for i in range(-4, 5):
        for j in range(-3, 3):
            x, y = ox + i * PITCH, oy + j * PITCH
            if abs(x) + BX.HOLE / 2 + 1.5 < hx and abs(y) + BX.HOLE / 2 + 1.5 < hy:
                F = BX.through(F, x, y, 0.0, FLOOR)
    return F


def build():
    b, mod, usb, strips, plugs = board()
    return dict(strip=strip(), box=box(), board=b, module=mod, usb=usb, strips=strips, plugs=plugs, clip=clip(), top=top(),
                fscrews=PC.union(PC.screw(x, y, FLOOR + LIP, T.FLOOR_L) for x, y in SCREWS), nuts=PC.union(PC.nut(x, y) for x, y in SCREWS),
                tscrews=PC.union(PC.screw(x, y, TOP_Z0 + BX.LID_T - ET.TOP_CB, ET.TOP_SCREW) for x, y in corners()))


def check(A):
    ok = True

    def line(what, good, got=''):
        nonlocal ok
        ok &= bool(good)
        print('  %-84s %s %s' % (what, got, 'ok' if good else 'FAIL'))
    print('--- seated (his board, pins up)')
    for a, b in (('box', 'board'), ('box', 'module'), ('box', 'usb'), ('box', 'strips'), ('box', 'plugs'), ('top', 'board'), ('top', 'strips'),
                 ('top', 'plugs'), ('clip', 'strips'), ('clip', 'plugs'), ('clip', 'box'), ('strip', 'box'), ('fscrews', 'box'), ('fscrews', 'module'),
                 ('fscrews', 'strip'), ('nuts', 'strip'), ('tscrews', 'top'), ('tscrews', 'box'), ('box', 'top')):
        v = vol(A[a], A[b]); line('the %s clears the %s' % (a, b), v < 1e-3, '%.3f mm3' % v)
    v = vol(A['box'], rect(X0 - MOD_OUT - 0.3, X1 + USB_OUT + 0.3, -BW / 2 - 0.3, BW / 2 + 0.3, BOARD_LO, BOARD_HI)); line('control: a board 0.3 bigger each side meets the walls', v > 1, '%.1f mm3' % v)
    v = vol(A['top'], A['plugs'].translate((0, 0.8, 0))); line('control: the plug rows 0.8 off their pins meet the slots\' edges', v > 1e-3, '%.1f mm3' % v)
    print('--- the board held: its real solids slid each way until they meet the box (C30, 2026-11-27)')
    brd = A['board'].union(A['module']).union(A['usb'])

    def free(w, d):
        lo, hi = 0.0, 4.0
        if vol(w, brd.translate(tuple(hi * c for c in d))) < 1e-3:
            return hi
        for _ in range(12):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if vol(w, brd.translate(tuple(mid * c for c in d))) < 1e-3 else (lo, mid)
        return lo
    run = {k: free(A['box'], d) for k, d in (('+x', (1, 0, 0)), ('-x', (-1, 0, 0)), ('+y', (0, 1, 0)), ('-y', (0, -1, 0)))}
    for k, f in run.items():
        line('the board slides %s %.2f before it meets the box (the 0.25 fit; the old box: 1.25 at +x)' % (k, f), 0.1 <= f <= 0.35, '%.2f' % f)
    old = free(box(with_stops=False), (1, 0, 0))
    line('control: the box without its stops lets the board slide +x %.2f (Zach: "about 2" in all)' % old, old > 1.0, '%.2f' % old)
    jam = [dz for dz in np.arange(0.5, RIM + 3.0, 0.5) if vol(A['box'], brd.translate((0, 0, dz))) > 1e-3]
    line('the board drops straight in from above, past the stops', not jam, 'meets the box %.1f up' % jam[0] if jam else '')
    jam = [dz for dz in np.arange(0.5, RIM + 3.0, 0.5) if vol(A['box'], brd.translate((0.4, 0, dz))) > 1e-3]
    line('control: the board 0.4 toward the USB end lands on a stop on the way down', bool(jam))
    v = vol(A['box'], rect(X0 - MOD_OUT, X0 - MOD_OUT + MOD[0], -(MOD[1] / 2 + 1.4), MOD[1] / 2 + 1.4, FLOOR_TOP, BOARD_LO))
    line('the module end\'s stops clear a module 1.4 wider each side than the listing\'s 18 (his photo: about 18.6)', v < 1e-3, '%.3f mm3' % v)
    v = vol(A['box'], rect(X1 + USB_OUT - 6.0, X1 + USB_OUT + 3.0, -5.0, 5.0, FLOOR_TOP + 0.2, BOARD_LO + 4.0))
    line('the USB end\'s stops clear his plug, about 10 across, at the socket', v < 1e-3, '%.3f mm3' % v)
    body, tips = clip_today()
    line('today\'s clip, its 2.1 solid part, clears the board by %.1f; its blades (3.0 free) reach it' % (ROOM - ET.CLIP_BODY), vol(body, A['board']) < 1e-6)
    line('the clip sits between the pin rows', vol(A['clip'], A['strips']) < 1e-6)
    line('the top\'s ring clears the header strips', vol(A['top'], A['strips']) < 1e-6, 'by %.1f' % (ROOM - PLUG_DEEP - STRIP_T))
    print('  the plugs\' tops stand %.1f over the top; the board lies on its module and USB, %.1f over the floor' % (BOARD_HI + STRIP_T + HOUSE - TOP_Z0 - BX.LID_T, MOD[2]))
    print('--- the screws')
    tail = T.FLOOR_L - LIP - FLOOR - PC.NUT_H
    line('floor: M3 x 8 through 1.8 and the 2.6 floor, the nut full, %.1f past it' % tail, tail >= 0.5)
    thread = ET.TOP_SCREW - (BX.LID_T - ET.TOP_CB)
    line('top: M3 x 10 sunk %.1f, %.1f of thread in the %.1f pilot' % (ET.TOP_CB, thread, PC.PILOT_DEEP), 8.0 <= thread <= PC.PILOT_DEEP - 0.5)
    line('the pilots end over the floor\'s underside (%.1f of plastic under them)' % (FLOOR + RIM - PC.PILOT_DEEP - FLOOR), FLOOR + RIM - PC.PILOT_DEEP >= FLOOR + 0.2)
    print('--- hole walls (K49)')
    z1 = FLOOR + RIM
    ok &= not HW.walls(A['box'], [(x, y, PC.PILOT, z1 - PC.PILOT_DEEP, z1) for x, y in corners()], 'box: the end blocks\' 3.1 pilots', wall=1.4, mouth=0.0)
    ok &= not HW.walls(A['box'], [(x, y, CB_D, FLOOR + LIP, FLOOR_TOP) for x, y in SCREWS], 'box: the head pockets', mouth=0.0)
    ok &= not HW.walls(A['top'], [(x, y, CB_D, TOP_Z0 + BX.LID_T - ET.TOP_CB, TOP_Z0 + BX.LID_T) for x, y in corners()], 'top: the head pockets', mouth=0.0)
    ok &= not HW.walls(A['top'], [(x, 0.0, BX.HOLE, TOP_Z0, TOP_Z0 + BX.LID_T) for x in (-CLIP_X, CLIP_X)], 'top: the clip\'s two holes')
    ok &= not HW.walls(A['strip'], [(x, y, BX.HOLE, 0.0, FLOOR) for x, y in SITES], 'strip: the 5.1 holes under the box')
    bad = HW.walls(A['box'].cut(rect(PX + 2.4, PX + 8, -OY - 1, OY + 1, 0, 100)), [(PX, PY, PC.PILOT, z1 - PC.PILOT_DEEP, z1)], 'control: an end cut back to 0.85 past its pilot', wall=1.4, mouth=0.0)
    line('control: a cut into a pilot\'s wall reads broken', bool(bad))
    print('--- the USB cable and the plugs\' wires')
    L = rect(X1 + USB_OUT, END_X + 30, -USB_WIN / 2 + 0.5, USB_WIN / 2 - 0.5, FLOOR_TOP + 0.2, BOARD_LO + 4.0)
    v = vol(A['box'].union(A['top']).union(A['tscrews']), L); line('open: the USB window, %.0f wide, straight out of the end' % USB_WIN, v < 1e-3, '%.3f mm3' % v)
    v = vol(BX.outer(OX, OY, FLOOR, FLOOR + RIM), L); line('control: a box with no window closes it', v > 1, '%.0f mm3' % v)
    print('--- the micro-USB plug (2026-11-27): a body up to %.0f x %.0f, centred on the socket, slid in along its real path' % PLUG_ENV)
    zc = FLOOR_TOP + USB[2] / 2
    plug = lambda w, h, x0=X1 + USB_OUT: rect(x0, END_X + 25, -w / 2, w / 2, zc - h / 2, zc + h / 2)
    for w, h in ((10.5, 7.0), (12.0, 8.5), PLUG_ENV):
        P = plug(w, h)
        v = vol(A['box'].union(A['top']).union(A['tscrews']).union(A['strip']), P)
        line('a plug body %.1f x %.1f passes the box, top and floor piece, up to the socket face' % (w, h), v < 1e-3, '%.3f mm3' % v)
    old = box(win=WIN_13, floor_slot=False)
    v = vol(old, plug(12.0, 8.5)); line('control: the 11-22 window (13 wide, floor whole) stops a 12 x 8.5 body', v > 1, '%.0f mm3' % v)
    v = vol(A['box'], plug(PLUG_ENV[0] + 2.0, PLUG_ENV[1]))
    line('control: a body 2 wider than the envelope meets the box (the envelope is the limit)', v > 1e-3, '%.1f mm3' % v)
    print('  the floor slot starts 0.3 under the socket face; the floor still carries the rest of the socket and the module')
    good, _ = MF.read(A['strip'], dict(box=A['box'], top=A['top'], floor_screws=A['fscrews'], nuts=A['nuts']), 'esp through', allow_under=('floor_screws', 'nuts'))
    line('drops onto the real floor; only the nuts and screw tails under it', good)
    print('  the box is %.1f x %.1f, %.1f tall with its top' % (2 * END_X, 2 * OY, RIM + BX.LID_T))
    return ok


def export(A):
    paths = {}
    for k, w in (('esp_box_through', A['box'].rotate((0, 0, 0), (1, 0, 0), 180)), ('esp_top_through', A['top'].rotate((0, 0, 0), (1, 0, 0), 180))):
        w = w.translate((0, 0, -w.val().BoundingBox().zmin))
        p = os.path.join(BX.PRINT, k + '.stl'); write_stl(w.val().wrapped, p, lin=0.02, ang=0.2)
        bad = OH.report(p, quiet=True)
        print('  %-16s %s\n    overhangs: %s' % (k, health(p)[1], '; '.join('z %.1f at (%.0f, %.0f) %.1f mm2' % (o['z'], o['xy'][0], o['xy'][1], o['hang']) for o in bad) or 'none'))
        paths[k] = p
    return paths


def slice_plate(paths):
    r = subprocess.run([sys.executable, os.path.join(config.REPO, 'tools', 'orca.py'), paths['esp_box_through'], paths['esp_top_through'], '--draft',
                        '--set', 'enable_support=1', '--set', 'support_on_build_plate_only=1', '--set', 'brim_type=outer_only', *PS.GRIP,
                        '--name', 'esp_through'], capture_output=True, text=True)
    print(r.stdout.strip()[-300:] or r.stderr[-600:])
    m = re.search(r'^\s+(.+?), ([\d.]+) g,', r.stdout, re.M)
    return dict(time=m.group(1).strip(), g=float(m.group(2))) if m else {}


def page(A, info):
    half = rect(-200, 200, -200, 0, -50, 200)
    COL = dict(strip=0x8fa3b8, box=0xe0b35c, stops=0xc8532a, board=0x2a4a9a, module=0xc3c8cf, usb=0x9aa0a8, strips=0x2b2b2b, plugs=0x3a3d43, clip=0xd9604a,
               top=0x5fb3a1, fscrews=0x55585e, nuts=0x8a8d93, tscrews=0x55585e)
    NAME = dict(strip='Floor (a piece of the real one)', box='ESP32 box', stops='End stops (new)', board='Your ESP32, pins up', module='Module (under the board)', usb='Micro-USB (under the board)',
                strips='Header strips', plugs='Dupont plugs (your 11)', clip='TPU clip (between the rows)', top='Top', fscrews='2 floor screws, M3 x 8',
                nuts='2 nuts under the floor', tscrews='4 top screws, M3 x 10, sunk')
    # shown as printed: floor down, no pegs (floor_down.py); the stops in their own colour
    A = dict(A, box=box(with_stops=False).cut(rect(-400, 400, -400, 400, -50, FLOOR)), stops=stops())
    items = []
    for k in ('strip', 'box', 'stops', 'board', 'module', 'usb', 'strips', 'plugs', 'clip', 'fscrews', 'nuts', 'top', 'tscrews'):
        for cut, w in (((True, A[k].cut(half)), (False, A[k])) if k in ('box', 'stops', 'top') else ((None, A[k]),)):
            V, F = mesh_of(w, 0.04)
            items.append(dict(k=k, name=NAME[k], color=COL[k], cut=cut, v=base64.b64encode(V.tobytes()).decode(), f=base64.b64encode(F.tobytes()).decode()))
    meta = dict(info=info, long=2 * END_X, wide=2 * OY, tall=RIM + BX.LID_T)
    html = open(os.path.join(HERE, 'esp_through_view_template.html'), encoding='utf-8').read().replace('/*DATA*/', 'window.PARTS=' + json.dumps(items) + ';window.META=' + json.dumps(meta) + ';')
    p = os.path.join(config.TWIN_OUT, 'esp_through_view.html'); open(p, 'w', encoding='utf-8').write(html)
    print('wrote %s (%.1f MB)' % (p, len(html) / 1e6))


if __name__ == '__main__':
    A = build()
    good = check(A)
    paths = export(A)
    ip = os.path.join(config.TWIN_OUT, 'esp_through_info.json')
    info = slice_plate(paths) if 'slice' in sys.argv[1:] else (json.load(open(ip)) if os.path.exists(ip) else {})
    json.dump(info, open(ip, 'w'))
    if os.path.exists(os.path.join(HERE, 'esp_through_view_template.html')):
        page(A, info)
    print('checks:', 'all pass' if good else 'SOMETHING FAILED')
    sys.exit(0 if good else 1)
