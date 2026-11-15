"""NOT PRINTED 2026-11-15: the drop sim (drop_fem.py) cracks the corner plates at their roots at 27-60 g; Zach asked for screws
through the peg spots instead (pack_through.py).

The pack box screwed down at its corners, with nuts under the floor (2026-11-15). Supersedes pack_screwed.py.

Zach's calls this morning:
  - the screw pads and their 6.3 holes "break the modular floor design" (K52 now reads that), and the pads' rings drooped (L28).
  - "I have nuts for m3 screws too so it could be as simple as putting a nut under the floor". His photo: an M3 through a standard
    5.1 hole with a nut on it sits clean.
  - "make the corners of the bottom of boxes one of two things, either a straight hole for the head of the screw to fit in or a place
    for one of your square plates. put a nut under the floor and screw it in". Drawn as the plate: a square plate at each bottom corner,
    over the nearest grid hole outside the box, an M3 down through it and the floor's own 5.1 hole into a nut.

What follows: nothing of the box goes into the floor, so the floor stays the spec; the box prints mouth up (floor on the bed), so its
plates, posts, slots and floor print with nothing hanging; the pegs go (they can't print mouth up): the four screws locate it. The top
keeps its four corner screws into the posts.

The requirement. The pack held through drops and a hard kick, upright and upside down, swapped by taking the top off; the box off the
floor with four screws and nuts; nothing in the floor but its own holes. What would kill it: the box slides on the floor (the screws sit
in 5.1 holes, 1.05 of play a side, held by clamping), a plate cracks off its post, the nut spins under the floor where nothing holds it.

    python builds/twin/pack_corners.py [slice]

Frame: pack_stack.py's; the floor is z 0..2.6. * = picked.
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
import pack_stack as PS
import hole_walls as HW
import modular_floor as MF
import overhangs as OH

PACK, A_, B_ = PS.PACK, PS.A_, PS.B_          # the pack 140 x 26 x 45.7; inside 140.5 x 26.5
BOT = BX.BOTTOM                 # 2.0: the plain floor again, nothing sunk in it
RIM = BOT + PACK[2] + SS.ROOM   # 50.7
TOP_Z0 = FLOOR + RIM
OX, OY = A_ / 2 + BX.T_W, B_ / 2 + BX.T_W      # 72.25, 15.25
PILOT, CLEAR = PS.PILOT, PS.CLEAR             # 3.1 tap, 3.5 pass
POST = 2 * (PILOT / 2 + 1.55)                 # 6.2: the top's corner screws, as pack_screwed
PX, PY = OX - POST / 2, B_ / 2 + POST / 2      # 69.15, 16.35
TOP_L, PILOT_DEEP = 12.0, 11.0                # his M3 x 12: 9.0 of thread in the post (the rig lid "fit quite well")
HEAD_D, HEAD_H = 5.7, 1.65                    # ISO 7380 M3; not calipered
NUT_AF, NUT_H = 5.5, 2.4                      # ISO 4032 M3; his nuts not calipered
PLATE_T = 3.0                   # * the corner plate
PLATE_HALF = 4.5                # * the plate's reach past its hole: the head (2.85) with 1.65 to spare
FLOOR_L = 10.0                  # * M3 x 10: 3.0 plate + 2.6 floor + 2.4 nut = 8.0, so 2.0 past the nut
NX, NY = 5 * PITCH, BX.ROWS[1] + PITCH        # the grid hole each plate sits over: (75, 22.5), the nearest outside the corner


def corners():
    return [(sx * PX, sy * PY) for sx in (-1, 1) for sy in (-1, 1)]


def nodes(dx=0.0):
    return [(sx * NX + dx, sy * NY) for sx in (-1, 1) for sy in (-1, 1)]


def box(plates=True):
    z0, z1 = FLOOR, FLOOR + RIM
    F = BX.outer(OX, OY, z0, z1)
    F = F.cut(rect(-A_ / 2, A_ / 2, -B_ / 2, B_ / 2, z0 + BOT, z1 + 1))
    F = F.cut(cq.Workplane('XY').workplane(offset=z1 - BX.LEAD).rect(A_, B_).workplane(offset=BX.LEAD + 0.01).rect(A_ + 2 * BX.LEAD + 0.02, B_ + 2 * BX.LEAD + 0.02).loft())
    for s in (-1, 1):
        F = F.cut(rect(*sorted((s * (A_ / 2 - 0.5), s * (OX + 1))), *PS.slot_y(s), z0 + BOT + PS.SLOT_Z0, z1 + 1))
    top = z0 + BOT + PACK[2]
    for s in (-1, 1):
        for c in (-35.0, 35.0):
            F = F.union(BX.ridge('y', s, B_ / 2, c, 20.0, top + 0.15))
    for x, y in corners():
        sx, sy = np.sign(x), np.sign(y)
        F = F.union(rect(*sorted((sx * (OX - POST), sx * OX)), *sorted((sy * (B_ / 2 + 0.5), sy * (B_ / 2 + POST))), z0, z1)
                    .edges('|Z and >Y' if sy > 0 else '|Z and <Y').fillet(1.0))
    if plates:
        for x, y in nodes():
            sx, sy = np.sign(x), np.sign(y)
            P = rect(*sorted((sx * (OX - POST), x + sx * PLATE_HALF)), *sorted((sy * OY, y + sy * PLATE_HALF)), z0, z0 + PLATE_T)
            F = F.union(P.edges('|Z').fillet(2.0))
            F = F.cut(cyl(CLEAR, z0 - 1.0, z0 + PLATE_T + 1.0, x, y))
    for x, y in corners():
        F = F.cut(cyl(PILOT, z1 - PILOT_DEEP, z1 + 1.0, x, y))
    return F


def top():
    T = BX.top_piece(A_, B_, RIM, BX.grid(np.arange(-60.0, 61.0, PITCH)), pads=())
    z0, z1 = TOP_Z0, TOP_Z0 + BX.LID_T
    for x, y in corners():
        sx, sy = np.sign(x), np.sign(y)
        T = T.union(rect(*sorted((sx * (OX - POST), sx * OX)), *sorted((sy * (OY - 2.0), sy * (B_ / 2 + POST))), z0, z1)
                    .edges('|Z and >Y' if sy > 0 else '|Z and <Y').fillet(1.0))
    for x, y in corners():
        T = T.cut(cyl(CLEAR, z0 - 1.0, z1 + 1.0, x, y))
    return T


def screw(x, y, z_head, L):
    return cyl(2.9, z_head - L, z_head, x, y).union(cyl(HEAD_D, z_head, z_head + HEAD_H, x, y))


def union(ws):
    out = None
    for w in ws:
        out = w if out is None else out.union(w)
    return out


def nut(x, y):
    return (cq.Workplane('XY').workplane(offset=-NUT_H).center(x, y).polygon(6, NUT_AF / np.cos(np.pi / 6)).extrude(NUT_H)
            .cut(cyl(3.0, -NUT_H - 1, 1, x, y)))


def strip():
    """a piece of the real floor: 2.6, 5.1 holes on the grid, nothing else (K52)"""
    hx, hy = NX + PLATE_HALF + 6.0, NY + PLATE_HALF + 6.0
    F = rect(-hx, hx, -hy, hy, 0.0, FLOOR).edges('|Z').fillet(3.0)
    ox, oy = MF.lattice()
    for i in range(-6, 7):
        for j in range(-3, 3):
            x, y = ox + i * PITCH, oy + j * PITCH
            if abs(x) + BX.HOLE / 2 + 1.5 < hx and abs(y) + BX.HOLE / 2 + 1.5 < hy:
                F = BX.through(F, x, y, 0.0, FLOOR)
    return F


def build():
    return dict(strip=strip(), box=box(), fscrews=union(screw(x, y, FLOOR + PLATE_T, FLOOR_L) for x, y in nodes()),
                nuts=union(nut(x, y) for x, y in nodes()), pack=PS.pack_solid(),
                under=PS.union([PS.clip_at(x, TOP_Z0, False) for x in PS.UNDER_X]), top=top(),
                tscrews=union(screw(x, y, TOP_Z0 + BX.LID_T, TOP_L) for x, y in corners()))


def check(A):
    ok = True

    def line(what, good, got=''):
        nonlocal ok
        ok &= bool(good)
        print('  %-78s %s %s' % (what, got, 'ok' if good else 'FAIL'))
    print('--- seated')
    for a, b in (('strip', 'box'), ('box', 'pack'), ('box', 'top'), ('top', 'pack'), ('box', 'under'), ('tscrews', 'pack'), ('tscrews', 'top'),
                 ('fscrews', 'box'), ('fscrews', 'strip'), ('fscrews', 'pack'), ('nuts', 'strip')):
        v = vol(A[a], A[b]); line('the %s clears the %s' % (a, b), v < 1e-3, '%.3f mm3' % v)
    v = vol(A['box'], rect(-PACK[0] / 2 - 0.3, PACK[0] / 2 + 0.3, -PACK[1] / 2 - 0.3, PACK[1] / 2 + 0.3, FLOOR + BOT + 1, FLOOR + 40)); line('control: a pack 0.3 bigger each side meets the box', v > 1, '%.1f mm3' % v)
    v = vol(A['strip'], union(screw(x, y, FLOOR + PLATE_T, FLOOR_L) for x, y in nodes(dx=PITCH / 2))); line('control: plates half a pitch off the grid put the screws in the floor', v > 1, '%.1f mm3' % v)
    print('--- the screws')
    tail = FLOOR_L - PLATE_T - FLOOR - NUT_H
    line('floor screws: M3 x %.0f through the %.1f plate and the %.1f floor, the nut full, %.1f past it' % (FLOOR_L, PLATE_T, FLOOR, tail), tail >= 0.5, '')
    line('the head (%.1f) bears on the plate, which reaches %.1f past the hole' % (HEAD_D, PLATE_HALF), PLATE_HALF >= HEAD_D / 2 + 1.0, '')
    line('the nut (%.1f across flats) covers the 5.1 hole: %.2f of floor under each flat' % (NUT_AF, (NUT_AF - BX.HOLE) / 2), NUT_AF > BX.HOLE, '')
    t = TOP_L - BX.LID_T
    line('corner screws: M3 x %.0f, %.1f of thread in the post, pilot %.0f deep' % (TOP_L, t, PILOT_DEEP), abs(t - 9.0) < 0.01, '')
    print('--- hole walls (K49)')
    z1 = FLOOR + RIM
    ok &= not HW.walls(A['box'], [(x, y, PILOT, z1 - PILOT_DEEP, z1) for x, y in corners()], 'box: the posts\' 3.1 holes (1.4 of their 1.55)', wall=1.4, mouth=0.0)
    ok &= not HW.walls(A['box'], [(x, y, CLEAR, FLOOR, FLOOR + PLATE_T) for x, y in nodes()], 'box: the plates\' 3.5 holes', mouth=0.0)
    ok &= not HW.walls(A['top'], [(x, y, CLEAR, TOP_Z0, TOP_Z0 + BX.LID_T) for x, y in corners()], 'top: its corner 3.5 holes', mouth=0.0)
    print('--- the leads leave by the corner slots')
    pb, pt = FLOOR + BOT, FLOOR + BOT + PACK[2]
    for s in (-1, 1):
        x = sorted((s * (A_ / 2 - 0.2), s * (OX + 25.0)))
        for n, notch, z in (('main', PS.MAIN_NOTCH, (pt - PS.MAIN_NOTCH[2], pt - PS.MAIN_NOTCH[1])), ('balance', PS.BAL_NOTCH, (pb + PS.BAL_NOTCH[1], pb + PS.BAL_NOTCH[2]))):
            L = rect(*x, *sorted((s * (PACK[1] / 2 - notch[0]), s * PACK[1] / 2)), *z)
            v = vol(A['box'].union(A['top']), L); line('open: the %s lead at the %s end, straight out' % (n, '+x' if s > 0 else '-x'), v < 1e-3, '%.3f mm3' % v)
    print('--- the modular floor (K52)')
    good, _ = MF.read(A['strip'], dict(box=A['box'], pack=A['pack'], top=A['top'], floor_screws=A['fscrews'], nuts=A['nuts']), 'pack corners',
                      allow_under=('floor_screws', 'nuts'))
    line('drops onto the real floor; only the nuts and screw tails under it (his call)', good, '')
    print('--- what it costs')
    print('  the box is %.1f long and %.1f wide at its plates (%.1f x %.1f before), %.1f tall with its top' % (2 * (NX + PLATE_HALF), 2 * (NY + PLATE_HALF), 2 * OX, 2 * (B_ / 2 + POST), RIM + BX.LID_T))
    return ok


def printed(A):
    flip = lambda w: w.rotate((0, 0, 0), (1, 0, 0), 180)
    return dict(pack_box_corners=A['box'], pack_top_corners=flip(A['top']), pack_floor_strip=A['strip'])   # the box mouth up


def export(A):
    good, paths = True, {}
    for k, w in printed(A).items():
        w = w.translate((0, 0, -w.val().BoundingBox().zmin))
        p = os.path.join(BX.PRINT, '%s.stl' % k)
        write_stl(w.val().wrapped, p, lin=0.02, ang=0.2)
        h_ok, msg = health(p); good &= bool(h_ok)
        bad = OH.report(p, quiet=True)
        good &= not bad
        b = w.val().BoundingBox()
        print('  %-18s %6.1f x %5.1f x %5.1f  %s %s; overhangs (K51): %s' % (k, b.xlen, b.ylen, b.zlen, 'ok ' if h_ok else 'BAD', msg,
              'none' if not bad else '; '.join('z %.1f at %s %.1f mm2' % (o['z'], tuple(o['xy']), o['hang']) for o in bad)))
        paths[k] = p
    return good, paths


def slice_all(paths):
    out = {}
    for name, keys in (('pack_corners_box', ('pack_box_corners', 'pack_top_corners')), ('pack_floor_strip', ('pack_floor_strip',))):
        r = subprocess.run([sys.executable, os.path.join(config.REPO, 'tools', 'orca.py'), *[paths[k] for k in keys], '--draft',
                            '--set', 'enable_support=0',  # the guard (K51) refuses if anything hangs
                            '--set', 'brim_type=outer_only', *PS.GRIP, '--name', name, '--out', os.path.join(config.TWIN_OUT, 'grid', 'gcode')],
                           capture_output=True, text=True)
        print(r.stdout.strip() or r.stderr[-800:])
        m = re.search(r'^\s+(.+?), ([\d.]+) g,', r.stdout, re.M)
        out[name] = dict(time=m.group(1).strip(), g=float(m.group(2))) if m else dict(time='', g=0.0)
    return out


def page(A, info):
    COL = dict(strip=0x8fa3b8, box=0xe0b35c, fscrews=0x55585e, nuts=0x8a8d93, pack=0x4a78b5, under=0xd9604a, top=0x5fb3a1, tscrews=0x55585e)
    NAME = dict(strip='Floor (a piece of the real one)', box='Pack box', fscrews='4 floor screws', nuts='4 nuts under the floor', pack='Your pack',
                under='2 TPU clips', top='Pack top', tscrews='4 corner screws')
    parts = []
    for i, k in enumerate(('strip', 'box', 'fscrews', 'nuts', 'pack', 'under', 'top', 'tscrews')):
        V, F = mesh_of(A[k], 0.05)
        parts.append(dict(k=k, name=NAME[k], color=COL[k], step=i, v=base64.b64encode(V.tobytes()).decode(), f=base64.b64encode(F.tobytes()).decode()))
    meta = dict(info=info, long=2 * (NX + PLATE_HALF), wide=2 * (NY + PLATE_HALF), tall=RIM + BX.LID_T)
    html = open(os.path.join(HERE, 'pack_corners_view_template.html'), encoding='utf-8').read().replace('/*DATA*/', 'window.PARTS=' + json.dumps(parts) + ';window.META=' + json.dumps(meta) + ';')
    p = os.path.join(config.TWIN_OUT, 'pack_corners_view.html')
    open(p, 'w', encoding='utf-8').write(html)
    print('wrote %s (%.1f MB)' % (p, len(html) / 1e6))


if __name__ == '__main__':
    A = build()
    good = check(A)
    g2, paths = export(A); good &= g2
    info = slice_all(paths) if 'slice' in sys.argv[1:] else {}
    if os.path.exists(os.path.join(HERE, 'pack_corners_view_template.html')):
        page(A, info)
    print('checks:', 'all pass' if good else 'SOMETHING FAILED')
    sys.exit(0 if good else 1)
