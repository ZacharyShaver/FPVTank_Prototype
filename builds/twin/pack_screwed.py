"""SUPERSEDED 2026-11-15 by pack_corners.py: the pads and 6.3 holes broke the modular floor (K52) and the pads' rings drooped (L28).

The pack box screwed down: its top screwed on at four corners, the box screwed to the floor through two hollow pegs (2026-11-14, late night).

Zach's calls tonight:
  - "drop the posts": the bench rig's corner posts are gone (one snapped at its root in a single drop, L27). The rig is now just a strip
    of floor, so the drop tests the joints the robot will use.
  - "for the new ones lets please try to have a screw hole on the corners of the normal lid" and "the tops corner screws, that works for
    me, ensure the walls are thickened to fit this well". The pack fills the box, so each corner screw goes into a post that thickens the
    long wall outward at that corner: 1.55 of plastic between the 3.1 hole and the pack, 1.55 outside it.
  - "the box should screw in with these pads hopefully if they work well": the box to the floor through two hollow 6 mm pegs on a
    diagonal, the screw from inside the box (pack out) into a pad under the floor. The screw pad test (printing tonight) decides the
    length; this draws M3 x 12, the one closest to a tested thread.

The requirement. The robot needs the pack held through drops and a hard kick, upright and upside down, swapped by taking the top off
(four screws), with its leads free at the corner slots. What would kill it: a corner screw strips or its post splits, the floor screws
strip in their pads, the top's tabs crack, the leads catch on a post. The bench test: build it on the strip, both sets of screws in, drop
it and kick it as the bay was, then upside down and shaken.

    python builds/twin/pack_screwed.py [slice]

Frame: pack_stack.py's. * = picked.
"""
import base64, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import numpy as np
import cadquery as cq
import config
from export import write_stl, health
from peg_test import rect, cyl, vol, FLOOR, mesh_of
import part_boxes as BX
import spring_stack as SS
import pack_stack as PS
import hole_walls as HW

PACK, A_, B_ = PS.PACK, PS.A_, PS.B_          # the pack 140 x 26 x 45.7 (his caliper's length); inside 140.5 x 26.5
BOT = 3.7                       # * the box's floor: thick enough to sink a screw head (1.65) under the pack with a 1.8 lip below it
RIM = BOT + PACK[2] + SS.ROOM   # 52.4: the clip keeps its 3.0 of room over the pack
TOP_Z0 = FLOOR + RIM
OX, OY = A_ / 2 + BX.T_W, B_ / 2 + BX.T_W      # the box's outside, half: 72.25, 15.25
PILOT, CLEAR = PS.PILOT, PS.CLEAR             # 3.1 tap, 3.5 pass: his screw plate and the rig lid ("screws fit quite well")
POST = 2 * (PILOT / 2 + 1.55) + 0.0           # 6.2 square: 1.55 of plastic each side of the hole, as the rig's posts
PY = B_ / 2 + POST / 2                         # the corner hole across: 16.35, so 1.55 between the hole and the pack
PX = OX - POST / 2                             # and along: 69.15, the post flush with the box's end
TOP_L = 12.0                    # his M3 x 12 through the 3.0 top: 9.0 of thread, the rig lid's
PILOT_DEEP = 11.0
HEAD_D, HEAD_H = 5.7, 1.65      # ISO 7380 M3 (Xem Studio sheet; his memory note)
CB_D, CB_DEEP = 6.4, 1.9        # * the head's pocket in the box floor: 0.35 a side, 0.25 under the floor's top
PEG_D, PEG_HOLE = 6.0, 6.3      # the screw pad test's hollow peg (B stations)
FLOOR_L = 12.0                  # * the floor screws: the screw pad test decides; M3 x 12 is B12 (7.6 of thread here)
SCREWED = [(-60.0, -7.5), (60.0, 7.5)]        # the two on a diagonal that located before, now hollow and screwed
STRIP_Y = PY + POST / 2 + 6.0   # the strip past the posts
PAD_D = 8.0


def corners():
    return [(sx * PX, sy * PY) for sx in (-1, 1) for sy in (-1, 1)]


def pad_h():
    return FLOOR_L - (BOT - CB_DEEP) - FLOOR + 0.5


def box(posts=True, counterbore=True):
    z0, z1 = FLOOR, FLOOR + RIM
    F = BX.outer(OX, OY, z0, z1)
    F = F.cut(rect(-A_ / 2, A_ / 2, -B_ / 2, B_ / 2, z0 + BOT, z1 + 1))
    F = F.cut(cq.Workplane('XY').workplane(offset=z1 - BX.LEAD).rect(A_, B_).workplane(offset=BX.LEAD + 0.01).rect(A_ + 2 * BX.LEAD + 0.02, B_ + 2 * BX.LEAD + 0.02).loft())
    for s in (-1, 1):                                      # the corner lead slots, as pack_stack's
        xs = sorted((s * (A_ / 2 - 0.5), s * (OX + 1)))
        F = F.cut(rect(*xs, *PS.slot_y(s), z0 + BOT + PS.SLOT_Z0, z1 + 1))
    top = z0 + BOT + PACK[2]
    for s in (-1, 1):
        for c in (-35.0, 35.0):
            F = F.union(BX.ridge('y', s, B_ / 2, c, 20.0, top + 0.15))
    if posts:
        for x, y in corners():
            sx, sy = np.sign(x), np.sign(y)
            F = F.union(rect(*sorted((sx * (OX - POST), sx * OX)), *sorted((sy * (B_ / 2 + 0.5), sy * (B_ / 2 + POST))), z0, z1)
                        .edges('|Z and >Y' if sy > 0 else '|Z and <Y').fillet(1.0))
        for x, y in corners():
            F = F.cut(cyl(PILOT, z1 - PILOT_DEEP, z1 + 1.0, x, y))
    for x, y in sorted(BX.PACK_PEGS):
        if (x, y) in SCREWED:
            F = F.union(cyl(PEG_D, z0 - PS.BX.PEG_LONG, z0 + 0.5, x, y).faces('<Z').chamfer(0.4))
        else:
            F = F.union(SS.peg(SS.BACK, x, y, z0))
    for x, y in SCREWED:
        F = F.cut(cyl(CLEAR, z0 - 5.0, z0 + BOT + 1.0, x, y))
        if counterbore:
            F = F.cut(cyl(CB_D, z0 + BOT - CB_DEEP, z0 + BOT + 1.0, x, y))
    return F


def top():
    T = BX.top_piece(A_, B_, RIM, BX.grid(np.arange(-60.0, 61.0, 15.0)), pads=())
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


def top_screws():
    S = None
    for x, y in corners():
        s = screw(x, y, TOP_Z0 + BX.LID_T, TOP_L)
        S = s if S is None else S.union(s)
    return S


def floor_screws():
    z = FLOOR + BOT - CB_DEEP
    return screw(*SCREWED[0], z, FLOOR_L).union(screw(*SCREWED[1], z, FLOOR_L))


def strip():
    hx, hy = OX + 6.0, STRIP_Y
    F = rect(-hx, hx, -hy, hy, 0.0, FLOOR).edges('|Z').fillet(3.0)
    P = pad_h()
    for x, y in SCREWED:
        F = F.union(cyl(PAD_D, -P, 0.5, x, y))
    for sx in (-1, 1):                                     # feet at the ends, the pads' height, so it stands level
        F = F.union(rect(*sorted((sx * (hx - 8.0), sx * hx)), -hy, hy, -P, 0.5))
    for x, y in BX.PACK_PEGS:
        if (x, y) in SCREWED:
            F = F.cut(cyl(PEG_HOLE, 0.0, FLOOR + 1.0, x, y)).cut(cyl(PILOT, -P - 1.0, 0.5, x, y))
        else:
            F = BX.through(F, x, y, 0.0, FLOOR)
    return F


def build():
    return dict(strip=strip(), box=box(), fscrews=floor_screws(), pack=PS.pack_solid().translate((0, 0, BOT - BX.BOTTOM)),
                under=PS.union([PS.clip_at(x, TOP_Z0, False) for x in PS.UNDER_X]), top=top(), tscrews=top_screws())


def check(A):
    ok = True

    def line(what, good, got=''):
        nonlocal ok
        ok &= bool(good)
        print('  %-76s %s %s' % (what, got, 'ok' if good else 'FAIL'))
    print('--- seated')
    for a, b in (('strip', 'box'), ('box', 'pack'), ('box', 'top'), ('top', 'pack'), ('fscrews', 'pack'), ('fscrews', 'box'), ('tscrews', 'pack'), ('tscrews', 'top'), ('box', 'under')):
        v = vol(A[a], A[b]); line('the %s clears the %s' % (a, b), v < 1e-3, '%.3f mm3' % v)
    v = vol(A['box'], rect(-PACK[0] / 2 - 0.3, PACK[0] / 2 + 0.3, -PACK[1] / 2 - 0.3, PACK[1] / 2 + 0.3, FLOOR + BOT + 1, FLOOR + 40)); line('control: a pack 0.3 bigger each side meets the box', v > 1, '%.1f mm3' % v)
    v = vol(box(counterbore=False), A['fscrews']); line('control: no head pocket, the floor screws\' heads stand in the box floor', v > 1, '%.1f mm3' % v)
    print('--- the screws')
    t = TOP_L - BX.LID_T
    line('corner screws: M3 x %.0f, %.1f of thread in the post (the rig lid held 9.0), pilot %.0f deep' % (TOP_L, t, PILOT_DEEP), abs(t - 9.0) < 0.01 and PILOT_DEEP > t, '')
    v = vol(A['box'], A['tscrews']); line('  their shanks sit in the 3.1 holes, with only the thread\'s bite in the post', v < 1e-3, '%.3f mm3' % v)
    line('floor screws: M3 x %.0f, %.1f of thread in the pad (B12 on the test), pad %.1f tall' % (FLOOR_L, FLOOR_L - (BOT - CB_DEEP) - FLOOR, pad_h()), True, '')
    v = vol(A['strip'], A['fscrews']); line('  in the 3.1 hole, ending 0.5 above the pad\'s bottom', v < 1e-3, '%.3f mm3' % v)
    print('--- hole walls (K49)')
    z1 = FLOOR + RIM
    ok &= not HW.walls(A['box'], [(x, y, PILOT, z1 - PILOT_DEEP, z1) for x, y in corners()], 'box: the corner posts\' 3.1 holes (1.4 of their 1.55)', wall=1.4, mouth=0.0)
    ok &= not HW.walls(A['top'], [(x, y, CLEAR, TOP_Z0, TOP_Z0 + BX.LID_T) for x, y in corners()], 'top: its corner 3.5 holes', mouth=0.0)
    ok &= not HW.walls(A['box'], [(x, y, CLEAR, FLOOR - BX.PEG_LONG + 0.4, FLOOR + BOT - CB_DEEP) for x, y in SCREWED], 'box: the hollow pegs\' 3.5 bores (1.0 of their 1.25)', mouth=0.0)
    ok &= not HW.walls(A['strip'], [(x, y, PILOT, -pad_h(), 0.0) for x, y in SCREWED], 'strip: the pads\' 3.1 holes', mouth=0.0)
    ok &= not HW.walls(A['strip'], [(x, y, BX.HOLE, 0.0, FLOOR) for x, y in BX.PACK_PEGS if (x, y) not in SCREWED], 'strip: the 5.1 peg holes')
    print('--- the leads leave by the corner slots, past the posts')
    pb, pt = FLOOR + BOT, FLOOR + BOT + PACK[2]
    for s in (-1, 1):
        x = sorted((s * (A_ / 2 - 0.2), s * (OX + 25.0)))
        for n, notch, z in (('main', PS.MAIN_NOTCH, (pt - PS.MAIN_NOTCH[2], pt - PS.MAIN_NOTCH[1])), ('balance', PS.BAL_NOTCH, (pb + PS.BAL_NOTCH[1], pb + PS.BAL_NOTCH[2]))):
            L = rect(*x, *sorted((s * (PACK[1] / 2 - notch[0]), s * PACK[1] / 2)), *z)
            v = vol(A['box'].union(A['top']), L); line('open: the %s lead at the %s end, straight out' % (n, '+x' if s > 0 else '-x'), v < 1e-3, '%.3f mm3' % v)
    v = vol(box(), rect(OX - 0.01, OX + 25, 4.0, 13.0, pb + 5, pt - 5).union(rect(-OX - 25, -OX + 0.01, -13.0, -4.0, pb + 5, pt - 5)))
    line('nothing of the box stands past its ends in the leads\' way', v < 1e-3, '%.3f mm3' % v)
    print('--- what it costs')
    print('  the box is %.1f wide at its corner posts (%.1f between them), %.1f tall with its top; the pad lifts the floor %.1f' % (2 * (B_ / 2 + POST), 2 * OY, RIM + BX.LID_T, pad_h()))
    return ok


def printed(A):
    flip = lambda w: w.rotate((0, 0, 0), (1, 0, 0), 180)
    return dict(pack_box_screwed=flip(A['box']), pack_top_screwed=flip(A['top']), pack_strip=flip(A['strip']))


def export(A):
    good, paths = True, {}
    for k, w in printed(A).items():
        w = w.translate((0, 0, -w.val().BoundingBox().zmin))
        p = os.path.join(BX.PRINT, '%s.stl' % k)
        write_stl(w.val().wrapped, p, lin=0.02, ang=0.2)
        h_ok, msg = health(p); good &= bool(h_ok)
        b = w.val().BoundingBox()
        print('  %-18s %6.1f x %5.1f x %5.1f  %s %s' % (k, b.xlen, b.ylen, b.zlen, 'ok ' if h_ok else 'BAD', msg))
        paths[k] = p
    return good, paths


def slice_all(paths):
    out = {}
    for name, keys in (('pack_screwed_box', ('pack_box_screwed', 'pack_top_screwed')), ('pack_strip', ('pack_strip',))):
        r = subprocess.run([sys.executable, os.path.join(config.REPO, 'tools', 'orca.py'), *[paths[k] for k in keys], '--draft', '--set', 'enable_support=1',  # L28: the pockets and the strip's rings hang
                            
                            '--set', 'brim_type=outer_only', *PS.GRIP, '--name', name, '--out', os.path.join(config.TWIN_OUT, 'grid', 'gcode')],
                           capture_output=True, text=True)
        print(r.stdout.strip() or r.stderr[-800:])
        m = re.search(r'^\s+(.+?), ([\d.]+) g,', r.stdout, re.M)
        out[name] = dict(time=m.group(1).strip(), g=float(m.group(2))) if m else dict(time='', g=0.0)
    return out


def page(A, info):
    COL = dict(strip=0x8fa3b8, box=0xe0b35c, fscrews=0x55585e, pack=0x4a78b5, under=0xd9604a, top=0x5fb3a1, tscrews=0x55585e)
    NAME = dict(strip='Floor strip', box='Pack box', fscrews='2 floor screws', pack='Your pack', under='2 TPU clips', top='Pack top', tscrews='4 corner screws')
    parts = []
    for i, k in enumerate(('strip', 'box', 'fscrews', 'pack', 'under', 'top', 'tscrews')):
        V, F = mesh_of(A[k], 0.05)
        parts.append(dict(k=k, name=NAME[k], color=COL[k], step=i, v=base64.b64encode(V.tobytes()).decode(), f=base64.b64encode(F.tobytes()).decode()))
    meta = dict(info=info, wide=2 * (B_ / 2 + POST), between=2 * OY, tall=RIM + BX.LID_T, pad=pad_h(), fthread=FLOOR_L - (BOT - CB_DEEP) - FLOOR)
    html = open(os.path.join(HERE, 'pack_screwed_view_template.html'), encoding='utf-8').read().replace('/*DATA*/', 'window.PARTS=' + json.dumps(parts) + ';window.META=' + json.dumps(meta) + ';')
    p = os.path.join(config.TWIN_OUT, 'pack_screwed_view.html')
    open(p, 'w', encoding='utf-8').write(html)
    print('wrote %s (%.1f MB)' % (p, len(html) / 1e6))


if __name__ == '__main__':
    A = build()
    good = check(A)
    g2, paths = export(A); good &= g2
    info = slice_all(paths) if 'slice' in sys.argv[1:] else {}
    if os.path.exists(os.path.join(HERE, 'pack_screwed_view_template.html')):
        page(A, info)
    print('checks:', 'all pass' if good else 'SOMETHING FAILED')
    sys.exit(0 if good else 1)
