"""The PCA9685 box screwed down through its own peg spots, nuts under the floor, vented, its top on sunk screws (2026-11-22).

Zach, 2026-11-22: "PCA9685", next of the boxes for the parts on hand, on the pack box's pattern; "heat vents should be going on the parts";
"Head pockets" on the tops, the top's screws into plastic "for now".

Carried over from the boxes on the bench:
  inside     part_boxes' PCA opening, 75.5 x 30.5, round his own case (PCA9685_Simple_Case, base and lid as he printed them) with the
             snap ridges just over the case's top that hold it, and a wire window in each long side and each end, open at the top.
             11-10/11-11: the case goes in; the box held through about 5 drops and a kick ("the stack didnt move at all"); the old top,
             held only by pegs, "slid off a bit" (this top screws down)
  screws     the pack box's: M3 x 8 through head pockets in a 3.7 box floor into nuts under the floor ("wont budge", 11-15)
  top        corner posts outside the long walls at the ends, as the vented pack box: 8.5 square, M3 x 10 sunk 1.9 into the top
  vents      the vented pack box's diamonds (10 pitch, 7 across, corner up) wherever the wire windows leave wall
New: the peg spots go 4 -> 6 (x -30, 0, 30 on both rows): the four corner ones take screws, the middle two locate.

Zach's 11-11 call, "lay the part as a part of the box ... the bottom portion where the pca sits in", fusing his case's base into the box,
isn't done here: the box prints mouth down, and the base's standoffs and pins would hang. His case drops in as before.

The requirement. The PCA stays in its case and the case in the box through drops and a kick, upright and upside down; the servo and
Dupont plugs stand up out of the board and their wires leave by the windows; the top stays on. What would kill it: the case lifts past the
ridges (only the top's ring is over it then), a nut pulls into the floor, a plug meets the top.

    python builds/twin/pca_through.py [slice]

Frame: part_boxes.py's. x along the case, y across (+y its V+ notch side), z up from the floor's underside. * = picked.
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

A_, B_ = BX.PCA_A, BX.PCA_B                   # 75.5 x 30.5: the tested opening round his case (75 x 30)
CASE = BX.CASE                                # (75, 30, 11.7): his case, base 10.2 and the lid's plate 1.5
OX, OY = A_ / 2 + BX.T_W, B_ / 2 + BX.T_W     # 39.75, 17.25
LIP, CB_D, CB_DEEP = T.LIP, T.CB_D, T.CB_DEEP
BOT = LIP + CB_DEEP                           # 3.7 (the 11-10 box: 2.0)
LIFT = BOT - BX.BOTTOM                        # 1.7: everything inside rides this much higher than in the 11-10 box
CASE_Z = FLOOR + BOT
CASE_TOP = CASE_Z + CASE[2]
BOARD_TOP = BX.BOARD_TOP + LIFT
RIM = BX.PCA_RIM + LIFT                       # 33.7: the same room over the case and plugs as the 11-10 box
TOP_Z0 = FLOOR + RIM
SITES = BX.grid((-30.0, 0.0, 30.0))
SCREWS = [(x, y) for x in (-30.0, 30.0) for y in (-7.5, 7.5)]
PEGS = [s for s in SITES if s not in SCREWS]
FLOOR_L = T.FLOOR_L
TOP_CB, TOP_SCREW = ET.TOP_CB, ET.TOP_SCREW   # 1.9, M3 x 10
POST = 8.5                                    # * as the vented pack box's posts
PX = OX - CB_D / 2 - 1.0 - 0.05               # 35.5
PY = B_ / 2 + PC.PILOT / 2 + 1.4 + 0.05       # 18.25
WIN_Z0 = CASE_Z + 8.0                         # the wire windows, as the 11-10 box: 8 over the case's bottom, open at the top
WIN_LONG = (-25.0, 25.0)
WIN_END = (-9.0, 9.0)


def corners():
    return [(sx * PX, sy * PY) for sx in (-1, 1) for sy in (-1, 1)]


def posts(z0, z1):
    F = None
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = rect(*sorted((sx * (OX - POST), sx * OX)), *sorted((sy * (B_ / 2 + 0.5), sy * (B_ / 2 + POST))), z0, z1).edges('|Z and %sY' % ('>' if sy > 0 else '<')).fillet(1.0)
            F = p if F is None else F.union(p)
    return F


def vent_sites():
    """(normal, side, u, z): diamonds on the wall the windows leave. Long walls: a 7.75 column from the window's end to the corner, but there the
    snap ridges hold the case and the posts stand behind the wall, so a diamond cuts one or the other; ends: 6.25 of wall beside the window, too
    narrow. Kept only where it misses both: none, so the four wire windows are the vents"""
    out = []
    ridge = (CASE_TOP + 0.15 - 0.5, CASE_TOP + 0.15 + 2 * BX.RIDGE + 0.3 + 0.5)
    h = ET.VD / 2
    lo, hi = FLOOR + BOT + ET.V_EDGE, FLOOR + RIM - BX.LEAD - 3.0
    for s in (-1, 1):
        for sx in (-1, 1):
            u0, u1 = WIN_LONG[1] + ET.V_EDGE, A_ / 2 - ET.V_EDGE          # 27.5 .. 35.25
            if u1 - u0 < ET.VD:
                continue
            c = sx * (u0 + u1) / 2
            for row in range(40):
                z = lo + h + row * ET.VP
                if z + h > hi:
                    break
                if z + h > ridge[0] and z - h < ridge[1]:
                    continue                                    # would cut a snap ridge
                if abs(c) + h > OX - POST - ET.V_EDGE:
                    continue                                    # would cut into a post
                out.append(('y', s, c, z))
    return out


def box(vent=True):
    z0, z1 = FLOOR, FLOOR + RIM
    F = BX.outer(OX, OY, z0, z1).union(posts(z0, z1))
    F = F.cut(rect(-A_ / 2, A_ / 2, -B_ / 2, B_ / 2, z0 + BOT, z1 + 1))
    F = F.cut(cq.Workplane('XY').workplane(offset=z1 - BX.LEAD).rect(A_, B_).workplane(offset=BX.LEAD + 0.01)
              .rect(A_ + 2 * BX.LEAD + 0.02, B_ + 2 * BX.LEAD + 0.02).loft())
    for s in (-1, 1):
        F = F.cut(rect(*WIN_LONG, *sorted((s * (B_ / 2 - 0.5), s * (OY + 1))), WIN_Z0, z1 + 1))
        F = F.cut(rect(*sorted((s * (A_ / 2 - 0.5), s * (OX + 1))), *WIN_END, WIN_Z0, z1 + 1))
    for s in (-1, 1):
        for c in (-29.0, 29.0):
            F = F.union(BX.ridge('y', s, B_ / 2, c, 6.0, CASE_TOP + 0.15))
    for x, y in corners():
        F = F.cut(cyl(PC.PILOT, z1 - PC.PILOT_DEEP, z1 + 1.0, x, y))
    for x, y in PEGS:
        F = F.union(SS.peg(SS.LOC, x, y, z0))
    seat = z0 + LIP
    for x, y in SCREWS:
        F = F.cut(cyl(CB_D, seat, z0 + BOT + 1.0, x, y)).cut(cyl(T.CLEAR, z0 - 1.0, seat + 0.5, x, y))
    if vent:
        for normal, s, u, z in vent_sites():
            F = F.cut(ET.diamond('y', u, z, *sorted((s * (B_ / 2 - 0.5), s * (OY + 1.0)))))
    return F


def top():
    Tp = BX.top_piece(A_, B_, RIM, BX.grid((-30.0, -15.0, 0.0, 15.0, 30.0)))
    z0, z1 = TOP_Z0, TOP_Z0 + BX.LID_T
    for sx in (-1, 1):
        for sy in (-1, 1):
            Tp = Tp.union(rect(*sorted((sx * (OX - POST), sx * OX)), *sorted((sy * (OY - 2.0), sy * (B_ / 2 + POST))), z0, z1)
                          .edges('|Z and %sY' % ('>' if sy > 0 else '<')).fillet(1.0))
    for x, y in corners():
        Tp = Tp.cut(cyl(T.CLEAR, z0 - 1.0, z1 + 1.0, x, y)).cut(cyl(CB_D, z1 - TOP_CB, z1 + 1.0, x, y))
    return Tp


def case_parts():
    """his case as two solids from his STLs, lifted with the box floor, and the drawn plugs"""
    Bo, Lo = BX.case_tris()
    return Bo + np.array([0, 0, LIFT]), Lo + np.array([0, 0, LIFT])


def case_box():
    return rect(-CASE[0] / 2, CASE[0] / 2, -CASE[1] / 2, CASE[1] / 2, CASE_Z, CASE_TOP)


def plugs():
    return PC.union([p.translate((0, 0, LIFT)) for p in BX.pca_plugs()])


def strip():
    hx, hy = OX + 6.0, OY + POST + 2.0
    F = rect(-hx, hx, -hy, hy, 0.0, FLOOR).edges('|Z').fillet(3.0)
    ox, oy = MF.lattice()
    for i in range(-5, 6):
        for j in range(-3, 3):
            x, y = ox + i * PITCH, oy + j * PITCH
            if abs(x) + BX.HOLE / 2 + 1.5 < hx and abs(y) + BX.HOLE / 2 + 1.5 < hy:
                F = BX.through(F, x, y, 0.0, FLOOR)
    return F


def build():
    return dict(strip=strip(), box=box(), fscrews=PC.union(PC.screw(x, y, FLOOR + LIP, FLOOR_L) for x, y in SCREWS),
                nuts=PC.union(PC.nut(x, y) for x, y in SCREWS), case=case_box(), plugs=plugs(), top=top(),
                tscrews=PC.union(PC.screw(x, y, TOP_Z0 + BX.LID_T - TOP_CB, TOP_SCREW) for x, y in corners()))


def check(A):
    ok = True

    def line(what, good, got=''):
        nonlocal ok
        ok &= bool(good)
        print('  %-82s %s %s' % (what, got, 'ok' if good else 'FAIL'))
    C = A['case']
    print('--- seated')
    for a, b in (('strip', 'box'), ('box', 'case'), ('box', 'top'), ('top', 'case'), ('top', 'plugs'), ('box', 'plugs'), ('tscrews', 'top'),
                 ('fscrews', 'box'), ('fscrews', 'strip'), ('fscrews', 'case'), ('nuts', 'strip')):
        v = vol(A[a], A[b]); line('the %s clears the %s' % (a, b), v < 1e-3, '%.3f mm3' % v)
    v = vol(A['box'], rect(-CASE[0] / 2 - 0.3, CASE[0] / 2 + 0.3, -CASE[1] / 2 - 0.3, CASE[1] / 2 + 0.3, CASE_Z + 1, CASE_Z + 6))
    line('control: a case 0.3 bigger each side meets the box', v > 1, '%.1f mm3' % v)
    v = vol(C, PC.union(PC.screw(x, y, FLOOR + LIP + 0.5, FLOOR_L) for x, y in SCREWS)); line('control: heads 0.5 proud of their seats meet the case', v > 1, '%.1f mm3' % v)
    v = vol(A['box'], PC.screw(0.0, 7.5, FLOOR + LIP, FLOOR_L)); line('control: a screw at a peg that stayed meets that peg', v > 1, '%.1f mm3' % v)
    ridge_lo = CASE_TOP + 0.15
    line('the snap ridges sit %.2f over his case\'s top, as the 11-10 box' % (ridge_lo - CASE_TOP), abs(ridge_lo - CASE_TOP - 0.15) < 1e-9)
    room = TOP_Z0 - (BOARD_TOP + BX.PLUG_SEAT + BX.PLUG)
    line('room over the drawn plugs (%.0f tall, a guess) under the top: %.1f, as the 11-10 box' % (BX.PLUG, room), abs(room - 9.2) < 0.05)
    v = vol(A['top'], A['plugs'].translate((0, 0, room + 0.5)))
    line('control: plugs %.1f taller meet the top' % (room + 0.5), v > 1e-3, '%.1f mm3' % v)
    print('--- the screws')
    tail = FLOOR_L - LIP - FLOOR - PC.NUT_H
    line('floor: M3 x 8 through 1.8 and the 2.6 floor, the nut full, %.1f past it' % tail, tail >= 0.5)
    thread = TOP_SCREW - (BX.LID_T - TOP_CB)
    line('top: M3 x 10 sunk %.1f, %.1f of thread in the %.1f pilot' % (TOP_CB, thread, PC.PILOT_DEEP), 8.0 <= thread <= PC.PILOT_DEEP - 0.5)
    line('two locating pegs left, at x 0, 15 apart', len(PEGS) == 2)
    print('--- hole walls (K49)')
    z1 = FLOOR + RIM
    ok &= not HW.walls(A['box'], [(x, y, PC.PILOT, z1 - PC.PILOT_DEEP, z1) for x, y in corners()], 'box: the posts\' 3.1 pilots', wall=1.4, mouth=0.0)
    ok &= not HW.walls(A['box'], [(x, y, CB_D, FLOOR + LIP, FLOOR + BOT) for x, y in SCREWS], 'box: the head pockets', mouth=0.0)
    ok &= not HW.walls(A['box'], [(x, y, T.CLEAR, FLOOR, FLOOR + LIP) for x, y in SCREWS], 'box: the 3.5 holes under them', mouth=0.0)
    ok &= not HW.walls(A['top'], [(x, y, CB_D, TOP_Z0 + BX.LID_T - TOP_CB, TOP_Z0 + BX.LID_T) for x, y in corners()], 'top: the head pockets', mouth=0.0)
    ok &= not HW.walls(A['top'], [(x, y, T.CLEAR, TOP_Z0, TOP_Z0 + BX.LID_T - TOP_CB) for x, y in corners()], 'top: the 3.5 holes under them', mouth=0.0)
    ok &= not HW.walls(A['strip'], [(x, y, BX.HOLE, 0.0, FLOOR) for x, y in SITES], 'strip: the 5.1 holes under the box')
    bad = HW.walls(A['box'].cut(rect(PX + 2.4, PX + 8, PY - 8, PY + 8, 0, 100)), [(PX, PY, PC.PILOT, z1 - PC.PILOT_DEEP, z1)], 'control: a post cut back to 0.85 past its pilot', wall=1.4, mouth=0.0)
    line('control: a cut into a pilot\'s wall reads broken', bool(bad))
    print('--- the wires leave by the four windows')
    for name, L in (('+y side', rect(WIN_LONG[0] + 0.5, WIN_LONG[1] - 0.5, B_ / 2 - 0.2, OY + 30, WIN_Z0 + 0.5, TOP_Z0 - 0.1)),
                    ('-y side', rect(WIN_LONG[0] + 0.5, WIN_LONG[1] - 0.5, -OY - 30, -B_ / 2 + 0.2, WIN_Z0 + 0.5, TOP_Z0 - 0.1)),
                    ('+x end', rect(A_ / 2 - 0.2, OX + 30, WIN_END[0] + 0.5, WIN_END[1] - 0.5, WIN_Z0 + 0.5, TOP_Z0 - 0.1)),
                    ('-x end', rect(-OX - 30, -A_ / 2 + 0.2, WIN_END[0] + 0.5, WIN_END[1] - 0.5, WIN_Z0 + 0.5, TOP_Z0 - 0.1))):
        v = vol(A['box'].union(A['tscrews']), L); line('open: the %s window, straight out' % name, v < 1e-3, '%.3f mm3' % v)
    v = vol(BX.outer(OX, OY, FLOOR, FLOOR + RIM), rect(-24, 24, B_ / 2 - 0.2, OY + 30, WIN_Z0 + 0.5, TOP_Z0 - 0.1)); line('control: a box with no windows closes them', v > 1, '%.0f mm3' % v)
    print('--- heat vents (the vented pack box diamonds)')
    S = vent_sites()
    area = 2 * (WIN_LONG[1] - WIN_LONG[0]) * (RIM - (WIN_Z0 - FLOOR)) + 2 * (WIN_END[1] - WIN_END[0]) * (RIM - (WIN_Z0 - FLOOR))
    print('  %d diamonds fit (each would cut a snap ridge or a post). The four wire windows are the vents: %.0f mm2 open, against the 833 of the ESC box diamonds' % (len(S), area))
    line('the windows give more opening than the ESC box diamonds', area > 833)
    if not S:
        print('--- the modular floor (K52)')
        good, _ = MF.read(A['strip'], dict(box=A['box'], case=A['case'], top=A['top'], floor_screws=A['fscrews'], nuts=A['nuts']), 'pca through',
                          allow_under=('floor_screws', 'nuts'))
        line('drops onto the real floor; only the nuts and screw tails under it', good)
        print('  the box is %.1f x %.1f at its posts, %.1f tall with its top (the 11-10 box: 79.5 x 34.5 x 35.0)' % (2 * OX, 2 * (B_ / 2 + POST), RIM + BX.LID_T))
        return ok
    solid = box(vent=False)
    gone = solid.val().Volume() - A['box'].val().Volume()
    line('the diamonds take their own area out of the walls', abs(gone - len(S) * ET.VD ** 2 / 2 * BX.T_W) < 0.05 * max(gone, 1) and gone > 0, '%.2f cm3' % (gone / 1000))
    wall = lambda path: [o for o in OH.patches(path) if abs(o['xy'][1]) > B_ / 2 - 1]
    base = len(wall(ET_flip(solid, 'pca_through_solid_ctl')))
    got = len(wall(ET_flip(A['box'], 'pca_through_box_ctl')))
    sq = len(wall(ET_flip(solid.cut(rect(PX - 4.5 - 3.5, PX - 4.5 + 3.5, -OY - 1, -B_ / 2 + 0.5, 12.0, 19.0)), 'pca_through_square_ctl')))
    line('the diamonds add nothing flat facing down (square control: %d more)' % (sq - base), got == base and sq > base, '%d, as the unvented box' % got)
    print('--- the modular floor (K52)')
    good, _ = MF.read(A['strip'], dict(box=A['box'], case=A['case'], top=A['top'], floor_screws=A['fscrews'], nuts=A['nuts']), 'pca through',
                      allow_under=('floor_screws', 'nuts'))
    line('drops onto the real floor; only the nuts and screw tails under it', good)
    print('  the box is %.1f x %.1f at its posts, %.1f tall with its top (the 11-10 box: 79.5 x 34.5 x 35.0)' % (2 * OX, 2 * (B_ / 2 + POST), RIM + BX.LID_T))
    return ok


def ET_flip(w, name):
    f = w.rotate((0, 0, 0), (1, 0, 0), 180)
    p = os.path.join(config.TWIN_OUT, name + '.stl')
    write_stl(f.translate((0, 0, -f.val().BoundingBox().zmin)).val().wrapped, p)
    return p


def export(A):
    good, paths = True, {}
    for k, w in (('pca_box_through', A['box']), ('pca_top_through', A['top'])):
        f = w.rotate((0, 0, 0), (1, 0, 0), 180)
        f = f.translate((0, 0, -f.val().BoundingBox().zmin))
        p = os.path.join(BX.PRINT, k + '.stl'); write_stl(f.val().wrapped, p, lin=0.02, ang=0.2)
        h_ok, msg = health(p); good &= bool(h_ok)
        bad = OH.report(p, quiet=True)
        print('  %-16s %s %s\n    overhangs: %s' % (k, 'ok ' if h_ok else 'BAD', msg, '; '.join('z %.1f at (%.0f, %.0f) %.1f mm2' % (o['z'], o['xy'][0], o['xy'][1], o['hang']) for o in bad) or 'none'))
        paths[k] = p
    return good, paths


def slice_plate(paths):
    r = subprocess.run([sys.executable, os.path.join(config.REPO, 'tools', 'orca.py'), paths['pca_box_through'], paths['pca_top_through'], '--draft',
                        '--set', 'enable_support=1', '--set', 'support_on_build_plate_only=1',
                        '--set', 'brim_type=outer_only', *PS.GRIP, '--name', 'pca_through'], capture_output=True, text=True)
    print(r.stdout.strip()[-400:] or r.stderr[-800:])
    m = re.search(r'^\s+(.+?), ([\d.]+) g,', r.stdout, re.M)
    return dict(time=m.group(1).strip(), g=float(m.group(2))) if m else {}


def page(A, info):
    half = rect(-200, 200, -200, 0, -50, 200)
    Bo, Lo = case_parts()
    COL = dict(strip=0x8fa3b8, box=0xe0b35c, fscrews=0x55585e, nuts=0x8a8d93, plugs=0x3a3d43, top=0x5fb3a1, tscrews=0x55585e)
    NAME = dict(strip='Floor (a piece of the real one)', box='PCA box', fscrews='4 floor screws, M3 x 8', nuts='4 nuts under the floor', plugs='Plugs (drawn 14 tall, a guess)',
                top='Top', tscrews='4 top screws, M3 x 10, heads sunk')
    items = []
    for k in ('strip', 'box', 'fscrews', 'nuts', 'plugs', 'top', 'tscrews'):
        for cut, w in (((True, A[k].cut(half)), (False, A[k])) if k in ('box', 'top') else ((None, A[k]),)):
            V, F = mesh_of(w, 0.04)
            items.append(dict(k=k, name=NAME[k], color=COL[k], cut=cut, v=base64.b64encode(V.tobytes()).decode(), f=base64.b64encode(F.tobytes()).decode()))
    for tri, n, c in ((Bo, 'Your case, base', 0xd9c39e), (Lo, 'Your case, lid', 0xc9b48c)):
        V = tri.reshape(-1, 3).astype('<f4'); F = np.arange(len(V), dtype='<u4')
        items.append(dict(k='case', name='Your PCA case', color=c, cut=None, v=base64.b64encode(V.tobytes()).decode(), f=base64.b64encode(F.tobytes()).decode()))
    meta = dict(info=info, long=2 * OX, wide=2 * (B_ / 2 + POST), tall=RIM + BX.LID_T)
    html = open(os.path.join(HERE, 'pca_through_view_template.html'), encoding='utf-8').read().replace('/*DATA*/', 'window.PARTS=' + json.dumps(items) + ';window.META=' + json.dumps(meta) + ';')
    p = os.path.join(config.TWIN_OUT, 'pca_through_view.html'); open(p, 'w', encoding='utf-8').write(html)
    print('wrote %s (%.1f MB)' % (p, len(html) / 1e6))


if __name__ == '__main__':
    A = build()
    good = check(A)
    g2, paths = export(A); good &= g2
    ip = os.path.join(config.TWIN_OUT, 'pca_through_info.json')
    info = slice_plate(paths) if 'slice' in sys.argv[1:] else (json.load(open(ip)) if os.path.exists(ip) else {})
    json.dump(info, open(ip, 'w'))
    if os.path.exists(os.path.join(HERE, 'pca_through_view_template.html')):
        page(A, info)
    print('checks:', 'all pass' if good else 'SOMETHING FAILED')
    sys.exit(0 if good else 1)
