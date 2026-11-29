"""The pack box screwed down through its own peg spots, nuts under the floor (2026-11-15, afternoon). An option to pack_corners.py.

Zach: "so the bottom of the box has 8? i think, pegs connect into the floor i was proposing to have essentially a hole straight through
the middle of the peg into the floor. if it completely removes the peg its fine, the other pegs would hold whats missing. try to find
an optimal placement". (The 140 box has 10 pegs: x -60..60 every 30, y +-7.5.)

Drawn: the 140 box (pack_stack.py) as it was, printed mouth down, keeping its pegs; at the chosen peg spots the peg goes and an M3 x 8
drops from inside the box (pack out) through the box floor and the floor's own 5.1 hole into a nut under the floor. The head sinks in a
pocket in the box floor, so the pack still sits flat: the floor goes 2.0 -> 3.7 (1.8 of it under the head), the pack rides 1.7 higher.
Printed mouth down, the pockets would break the floor's bridge and their seats would hang, so each is sealed by a 0.2 skin at its mouth
(cut out with a knife) and another over the 3.5 hole at its seat (poked out by the screw): sacrificial layers. The top keeps pack_corners' four corner screws into the corner posts.

Where the screws go: rank() puts the box on every 2, 3 and 4 of the 10 spots, as a stiff box on stretchy screws, and reads the worst
screw's pull for each way it can land (upside down, on either side, on either end). The one on the floor's own grid wins when it takes
the hardest landing before a screw pulls through, with at least two pegs left far apart to locate it.

The requirement. The pack held through drops and a hard kick, upright and upside down, swapped by taking the top off; the box held by
screws in the floor's own holes, nothing else in the floor. What would kill it: a nut pulls into the floor's 5.1 hole (0.2 of floor under
each flat), a head pulls through the 1.8 under it, the box slides on its pegs.

    python builds/twin/pack_through.py [rank] [slice]

Frame: pack_stack.py's; the floor is z 0..2.6. * = picked.
"""
import base64, itertools, json, os, re, subprocess, sys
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
import pack_corners as PC
import hole_walls as HW
import modular_floor as MF
import overhangs as OH

INSIDE = 138.0                  # the box inside, end to end. Zach 2026-11-15: "138 should be the sizing for the pack to slide into on the
                                # inner part of the box. ive done this before and can somewhat eyeball these things". At 140.5 the pack
                                # slid and rattled (pack-140 #1, #5). His caliper read the pack 139 (140?) on 11-14: those two disagree
PACK = (INSIDE - 2 * BX.FIT, PS.PACK[1], PS.PACK[2])   # the pack as this fit draws it, 137.5 long, so the checks read 0.25 a side
A_, B_ = INSIDE, PS.B_
OX, OY = A_ / 2 + BX.T_W, B_ / 2 + BX.T_W      # 71.0, 15.25
POST, PILOT = PC.POST, PC.PILOT
PX, PY = OX - POST / 2, B_ / 2 + POST / 2      # 67.9, 16.35
TOP_L, PLATE_T = PC.TOP_L, 0.0                 # no plates (drop_fem reads PLATE_T)
HEAD_D, HEAD_H = PC.HEAD_D, PC.HEAD_H         # ISO 7380 M3, not calipered
NUT_AF, NUT_H = PC.NUT_AF, PC.NUT_H           # ISO 4032 M3, not calipered
CLEAR = PC.CLEAR                              # 3.5 pass
CB_D, CB_DEEP = 6.4, 1.9        # * the head's pocket: 0.35 a side, the head 0.25 under the floor's top (pack_screwed's)
LIP = 1.8                       # * box floor under the head
BOT = LIP + CB_DEEP             # 3.7
SKIN = 0.2                      # one 0.2 layer over the 3.5 hole at the pocket's seat, poked out by the screw
RIDGES = True                   # the snap ridges over the pack's top (pack_tall.py drops them: the top's ring would meet them)
MOUTH_SKIN = 0.2                # and one over the pocket's mouth, so the box floor bridges whole mouth down (K51 found the open pockets
                                # leave bridge lines ending in air: no direction misses all four). Cut out with a knife
RIM = BOT + PACK[2] + SS.ROOM   # 52.4
TOP_Z0 = FLOOR + RIM
FLOOR_L = 8.0                   # M3 x 8: 1.8 lip + 2.6 floor + 2.4 nut = 6.8, so 1.2 past the nut
SITES = sorted(BX.PACK_PEGS)    # the 10 peg spots
SCREWS = [(-60.0, -7.5), (-60.0, 7.5), (60.0, -7.5), (60.0, 7.5)]   # rank() picks; see main
# for rank(): the load, all guesses
MASS_G = 300.0 + 55.0 + 13.0    # * pack (not weighed) + box + top
CG_Z = BOT + PACK[2] / 2        # over the floor's top: the pack's middle
NUT_N = 0.0                     # filled below: what one nut takes before it crushes into the 5.1 hole
HEAD_N = 0.0
CRUSH, SHEAR = 60.0, 20.0       # * MPa: PLA crushed under the nut, sheared round the head
NUT_N = CRUSH * (np.sqrt(3) / 2 * NUT_AF ** 2 - np.pi * BX.HOLE ** 2 / 4)   # 5.8 mm2 under the nut -> ~350 N
HEAD_N = SHEAR * np.pi * HEAD_D * LIP                                     # punching the 1.8 round the head -> ~640 N


def corners():
    return [(sx * PX, sy * PY) for sx in (-1, 1) for sy in (-1, 1)]


def pack_solid():
    return rect(-PACK[0] / 2, PACK[0] / 2, -PACK[1] / 2, PACK[1] / 2, FLOOR + BOT, FLOOR + BOT + PACK[2])


# ---------------------------------------------------------------- placement
def pulls(S, pegs_xy=None):
    """worst screw pull per g of landing (N) for each landing, a stiff box on equal screws. S: [(x, y)]"""
    P = np.array(S, float); W = MASS_G * 9.81e-3; M = W * CG_Z
    out = {}
    # upside down: the whole weight pulls up at the middle; screws take t = a + b x + c y (a stiff plate on springs)
    A = np.c_[np.ones(len(P)), P]; b = np.array([W, 0.0, 0.0])
    t = A @ np.linalg.lstsq(A.T @ A, b, rcond=None)[0]
    balanced = np.abs(A.T @ t - b).max() < 1e-6 * W and t.min() > 0   # screws all to one side of the middle can't hold it level
    out['upside down'] = t.max() if balanced else np.inf
    # sideways / endways: tips about the box's bottom edge on the side it lands on; screws stretch with distance from that edge
    for name, ax, edge in (('side +y', 1, OY), ('side -y', 1, -OY), ('end +x', 0, OX), ('end -x', 0, -OX)):
        d = np.abs(edge - P[:, ax])
        # the screws on one end (or one side) take the moment; along the edge, a stiff box spreads it, but only where screws are
        out[name] = M * d.max() / (d ** 2).sum()
    return out


def located(S):
    """the two pegs left that sit farthest apart, and how far"""
    left = [p for p in SITES if p not in S]
    if len(left) < 2:
        return None, 0.0
    best = max(itertools.combinations(left, 2), key=lambda ab: np.hypot(ab[0][0] - ab[1][0], ab[0][1] - ab[1][1]))
    return best, np.hypot(best[0][0] - best[1][0], best[0][1] - best[1][1])


def rank(quiet=False):
    cap = min(NUT_N, HEAD_N)
    rows = []
    for n in (2, 3, 4):
        for S in itertools.combinations(SITES, n):
            p = pulls(S); worst = max(p, key=p.get)
            loc, span = located(S)
            if span < 60.0:            # two pegs well apart, or it can turn on them
                continue
            rows.append(dict(S=S, n=n, worst=worst, per_g=p[worst], g=cap / p[worst], p=p, loc=loc, span=span))
    # ties: the worst landing first, then the next worst, and so on (the side landing ties every layout with screws on both rows)
    key = lambda r: tuple(np.round(sorted(r['p'].values(), reverse=True), 3)) + (-r['span'],)
    best = {n: min((r for r in rows if r['n'] == n), key=key) for n in (2, 3, 4)}
    ref = pulls(PC.nodes()); ref_g = cap / max(ref.values())
    if not quiet:
        print('--- where the screws go (stiff box, %.0f g at %.1f over the floor; a screw lets go at %.0f N: nut %.0f, head %.0f)' % (MASS_G, CG_Z, cap, NUT_N, HEAD_N))
        print('  %-44s %-14s %9s %7s' % ('screws', 'worst landing', 'N per g', 'lets go'))
        for n in (2, 3, 4):
            r = best[n]
            print('  best %d: %-36s %-14s %9.2f %5.0f g' % (n, ' '.join('(%+.0f,%+.1f)' % s for s in r['S']), r['worst'], r['per_g'], r['g']))
        some = [('2 in the middle', [(0.0, -7.5), (0.0, 7.5)]), ('2 on a diagonal', [(-60.0, -7.5), (60.0, 7.5)]),
                ('4 at +-30', [(x, y) for x in (-30.0, 30.0) for y in (-7.5, 7.5)]), ('4 at +-60', [(x, y) for x in (-60.0, 60.0) for y in (-7.5, 7.5)])]
        print('  each landing, g before a screw lets go:')
        L = list(ref)
        print('    %-40s' % '' + ''.join('%13s' % k for k in L))
        for name, S in [('best %d' % n, best[n]['S']) for n in (2, 3, 4)] + some + [('ref: corner plates', PC.nodes())]:
            p = pulls(S)
            print('    %-40s' % name + ''.join('%11.0f g' % (cap / p[k]) for k in L))
        print('  %-44s %-14s %9.2f %5.0f g  (the screws; its plates crack first, 27-60 g)' % ('ref: corner plates (+-75, +-22.5)', max(ref, key=ref.get), max(ref.values()), ref_g))
    return best, rows


# ---------------------------------------------------------------- the parts
def box(screws=SCREWS, skin=False):
    z0, z1 = FLOOR, FLOOR + RIM
    F = BX.outer(OX, OY, z0, z1)
    F = F.cut(rect(-A_ / 2, A_ / 2, -B_ / 2, B_ / 2, z0 + BOT, z1 + 1))
    F = F.cut(cq.Workplane('XY').workplane(offset=z1 - BX.LEAD).rect(A_, B_).workplane(offset=BX.LEAD + 0.01).rect(A_ + 2 * BX.LEAD + 0.02, B_ + 2 * BX.LEAD + 0.02).loft())
    for s in (-1, 1):
        F = F.cut(rect(*sorted((s * (A_ / 2 - 0.5), s * (OX + 1))), *PS.slot_y(s), z0 + BOT + PS.SLOT_Z0, z1 + 1))
    top = z0 + BOT + PACK[2]
    for s in ((-1, 1) if RIDGES else ()):
        for c in (-35.0, 35.0):
            F = F.union(BX.ridge('y', s, B_ / 2, c, 20.0, top + 0.15))
    for x, y in corners():
        sx, sy = np.sign(x), np.sign(y)
        F = F.union(rect(*sorted((sx * (OX - POST), sx * OX)), *sorted((sy * (B_ / 2 + 0.5), sy * (B_ / 2 + POST))), z0, z1)
                    .edges('|Z and >Y' if sy > 0 else '|Z and <Y').fillet(1.0))
        F = F.cut(cyl(PC.PILOT, z1 - PC.PILOT_DEEP, z1 + 1.0, x, y))
    loc, _ = located(screws)
    for x, y in SITES:
        if (x, y) not in screws:
            F = F.union(SS.peg(SS.LOC if (x, y) in loc else SS.BACK, x, y, z0))
    seat = z0 + LIP
    for x, y in screws:
        F = F.cut(cyl(CB_D, seat, z0 + BOT - (MOUTH_SKIN if skin else -1.0), x, y))
        F = F.cut(cyl(CLEAR, z0 - 1.0, seat - (SKIN if skin else -0.5), x, y))
    return F


def strip():
    """a piece of the real floor: 2.6, 5.1 holes on the grid, nothing else (K52)"""
    hx, hy = OX + 8.0, OY + 8.0
    F = rect(-hx, hx, -hy, hy, 0.0, FLOOR).edges('|Z').fillet(3.0)
    ox, oy = MF.lattice()
    for i in range(-6, 7):
        for j in range(-3, 3):
            x, y = ox + i * PITCH, oy + j * PITCH
            if abs(x) + BX.HOLE / 2 + 1.5 < hx and abs(y) + BX.HOLE / 2 + 1.5 < hy:
                F = BX.through(F, x, y, 0.0, FLOOR)
    return F


def build(screws=SCREWS):
    return dict(strip=strip(), box=box(screws), fscrews=PC.union(PC.screw(x, y, FLOOR + LIP, FLOOR_L) for x, y in screws),
                nuts=PC.union(PC.nut(x, y) for x, y in screws), pack=pack_solid(),
                under=PS.union([PS.clip_at(x, TOP_Z0, False) for x in PS.UNDER_X]), top=top(),
                tscrews=PC.union(PC.screw(x, y, TOP_Z0 + BX.LID_T, PC.TOP_L) for x, y in corners()))


def top():
    T = BX.top_piece(A_, B_, RIM, BX.grid(np.arange(-60.0, 61.0, PITCH)), pads=())
    z0, z1 = TOP_Z0, TOP_Z0 + BX.LID_T
    for x, y in corners():
        sx, sy = np.sign(x), np.sign(y)
        T = T.union(rect(*sorted((sx * (OX - POST), sx * OX)), *sorted((sy * (OY - 2.0), sy * (B_ / 2 + POST))), z0, z1)
                    .edges('|Z and >Y' if sy > 0 else '|Z and <Y').fillet(1.0))
        T = T.cut(cyl(CLEAR, z0 - 1.0, z1 + 1.0, x, y))
    return T


def check(A, screws=SCREWS):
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
    v = vol(A['pack'], PC.union(PC.screw(x, y, FLOOR + LIP + 0.5, FLOOR_L) for x, y in screws)); line('control: heads 0.5 proud of their seats meet the pack', v > 1, '%.1f mm3' % v)
    v = vol(A['box'], PC.union(PC.screw(x + PITCH, y, FLOOR + LIP, FLOOR_L) for x, y in screws if x < 0)); line('control: a screw at a peg that stayed meets that peg', v > 1, '%.1f mm3' % v)
    v = vol(box(screws, skin=True), A['fscrews']); line('the print\'s 0.2 skin over each hole is where the screw goes (poked out)', v > 0.5, '%.1f mm3' % v)
    print('--- the screws')
    tail = FLOOR_L - LIP - FLOOR - NUT_H
    line('M3 x %.0f through the %.1f under the head and the %.1f floor, the nut full, %.1f past it' % (FLOOR_L, LIP, FLOOR, tail), tail >= 0.5, '')
    line('head %.2f under the box floor\'s top' % (BOT - LIP - HEAD_H), BOT - LIP - HEAD_H >= 0.2, '')
    line('the nut (%.1f across flats) covers the 5.1 hole: %.2f of floor under each flat' % (NUT_AF, (NUT_AF - BX.HOLE) / 2), NUT_AF > BX.HOLE, '')
    loc, span = located(screws)
    line('two locating pegs left, %.0f apart: %s' % (span, loc), span >= 60.0, '')
    print('--- hole walls (K49)')
    z1 = FLOOR + RIM
    ok &= not HW.walls(A['box'], [(x, y, PC.PILOT, z1 - PC.PILOT_DEEP, z1) for x, y in corners()], 'box: the posts\' 3.1 holes (1.4 of their 1.55)', wall=1.4, mouth=0.0)
    ok &= not HW.walls(A['box'], [(x, y, CB_D, FLOOR + LIP, FLOOR + BOT) for x, y in screws], 'box: the head pockets', mouth=0.0)
    ok &= not HW.walls(A['strip'], [(x, y, BX.HOLE, 0.0, FLOOR) for x, y in SITES], 'strip: the 5.1 holes')
    print('--- the leads leave by the corner slots')
    pb, pt = FLOOR + BOT, FLOOR + BOT + PACK[2]
    for s in (-1, 1):
        x = sorted((s * (A_ / 2 - 0.2), s * (OX + 25.0)))
        for n, notch, z in (('main', PS.MAIN_NOTCH, (pt - PS.MAIN_NOTCH[2], pt - PS.MAIN_NOTCH[1])), ('balance', PS.BAL_NOTCH, (pb + PS.BAL_NOTCH[1], pb + PS.BAL_NOTCH[2]))):
            L = rect(*x, *sorted((s * (PACK[1] / 2 - notch[0]), s * PACK[1] / 2)), *z)
            v = vol(A['box'].union(A['top']), L); line('open: the %s lead at the %s end, straight out' % (n, '+x' if s > 0 else '-x'), v < 1e-3, '%.3f mm3' % v)
    print('--- the modular floor (K52)')
    good, _ = MF.read(A['strip'], dict(box=A['box'], pack=A['pack'], top=A['top'], floor_screws=A['fscrews'], nuts=A['nuts']), 'pack through',
                      allow_under=('floor_screws', 'nuts'))
    line('drops onto the real floor; only the nuts and screw tails under it (his call)', good, '')
    print('  the box is %.1f x %.1f at its posts, %.1f tall with its top (corner plates: 159 x 54 x 53.7)' % (2 * OX, 2 * (B_ / 2 + POST), RIM + BX.LID_T))
    return ok


def printed(A):
    flip = lambda w: w.rotate((0, 0, 0), (1, 0, 0), 180)
    return dict(pack_box_through=flip(box(SCREWS, skin=True)), pack_top_through=flip(A['top']), pack_floor_strip_through=A['strip'])   # box mouth down, as the 140 box


def export(A):
    good, paths = True, {}
    for k, w in printed(A).items():
        w = w.translate((0, 0, -w.val().BoundingBox().zmin))
        p = os.path.join(BX.PRINT, '%s.stl' % k)
        write_stl(w.val().wrapped, p, lin=0.02, ang=0.2)
        h_ok, msg = health(p)
        if not h_ok and k == 'pack_box_through' and 'bodies=%d ' % (1 + len(SCREWS)) in msg + ' ' and 'watertight=True' in msg and 'self-int=0' in msg:
            h_ok, msg = True, msg + ' (the 4 extra are the sealed head pockets, by design)'
        good &= bool(h_ok)
        bad = OH.report(p, quiet=True)
        good &= not bad
        b = w.val().BoundingBox()
        print('  %-26s %6.1f x %5.1f x %5.1f  %s %s; overhangs (K51): %s' % (k, b.xlen, b.ylen, b.zlen, 'ok ' if h_ok else 'BAD', msg,
              'none' if not bad else '; '.join('z %.1f at %s %.1f mm2' % (o['z'], tuple(o['xy']), o['hang']) for o in bad)))
        paths[k] = p
    return good, paths


def slice_all(paths):
    out = {}
    for name, keys in (('pack_through_box', ('pack_box_through', 'pack_top_through')), ('pack_floor_strip_through', ('pack_floor_strip_through',))):
        r = subprocess.run([sys.executable, os.path.join(config.REPO, 'tools', 'orca.py'), *[paths[k] for k in keys], '--draft',
                            '--set', 'enable_support=0',  # the guard (K51) refuses if anything hangs
                            '--set', 'brim_type=outer_only', *PS.GRIP, '--name', name, '--out', os.path.join(config.TWIN_OUT, 'grid', 'gcode')],
                           capture_output=True, text=True)
        print(r.stdout.strip() or r.stderr[-800:])
        m = re.search(r'^\s+(.+?), ([\d.]+) g,', r.stdout, re.M)
        out[name] = dict(time=m.group(1).strip(), g=float(m.group(2))) if m else dict(time='', g=0.0)
    return out


LAYOUTS = {'4 at the end pegs': SCREWS, '2 in the middle': [(0.0, -7.5), (0.0, 7.5)], '2 on a diagonal': [(-60.0, -7.5), (60.0, 7.5)],
           '4 at +-30': [(x, y) for x in (-30.0, 30.0) for y in (-7.5, 7.5)]}
FEM_JSON = os.path.join(config.TWIN_OUT, 'pack_through_fem.json')


def fem(h=0.75):
    """the box itself in drop_fem's solver, per layout: the first spot to crack in each landing (solid skins)"""
    import drop_fem as D
    rows = []
    for name in ('4 at the end pegs', '2 in the middle', '2 on a diagonal'):
        S = LAYOUTS[name]
        for case, spots, _, _ in D.run(box(S), S, FLOOR + LIP, BOT, h, geo=T_SELF):
            p, v = spots[0]
            rows.append([name, case.split(':')[0], D.where(p, BOT, FLOOR + LIP, T_SELF), D.SIGMA / v])
    json.dump(rows, open(FEM_JSON, 'w'))
    return rows


def page(A, info):
    COL = dict(strip=0x8fa3b8, box=0xe0b35c, fscrews=0x55585e, nuts=0x8a8d93, pack=0x4a78b5, under=0xd9604a, top=0x5fb3a1, tscrews=0x55585e)
    NAME = dict(strip='Floor (a piece of the real one)', box='Pack box', fscrews='4 floor screws', nuts='4 nuts under the floor', pack='Your pack',
                under='2 TPU clips', top='Pack top', tscrews='4 corner screws')
    parts = []
    for i, k in enumerate(('strip', 'box', 'fscrews', 'nuts', 'pack', 'under', 'top', 'tscrews')):
        V, F = mesh_of(A[k], 0.05)
        parts.append(dict(k=k, name=NAME[k], color=COL[k], step=i, v=base64.b64encode(V.tobytes()).decode(), f=base64.b64encode(F.tobytes()).decode()))
    cap = min(NUT_N, HEAD_N)
    cols = ['upside down', 'side +y', 'side -y', 'end +x', 'end -x']
    rk = dict(cols=cols, rows=[[n, [cap / pulls(S)[c] for c in cols]] for n, S in LAYOUTS.items()] + [['corner plates (ref)', [cap / pulls(PC.nodes())[c] for c in cols]]])
    fm = json.load(open(FEM_JSON)) if os.path.exists(FEM_JSON) else []
    meta = dict(info=info, long=2 * OX, wide=2 * (B_ / 2 + POST), tall=RIM + BX.LID_T, rank=rk, fem=fm)
    html = open(os.path.join(HERE, 'pack_through_view_template.html'), encoding='utf-8').read().replace('/*DATA*/', 'window.PARTS=' + json.dumps(parts) + ';window.META=' + json.dumps(meta) + ';')
    p = os.path.join(config.TWIN_OUT, 'pack_through_view.html')
    open(p, 'w', encoding='utf-8').write(html)
    print('wrote %s (%.1f MB)' % (p, len(html) / 1e6))


T_SELF = sys.modules[__name__]


if __name__ == '__main__':
    best, _ = rank()
    if 'rank' in sys.argv[1:]:
        sys.exit(0)
    A = build()
    good = check(A)
    g2, paths = export(A); good &= g2
    ip = os.path.join(config.TWIN_OUT, 'pack_through_info.json')
    info = slice_all(paths) if 'slice' in sys.argv[1:] else (json.load(open(ip)) if os.path.exists(ip) else {})
    json.dump(info, open(ip, 'w'))
    if 'fem' in sys.argv[1:]:
        for r in fem():
            print('  fem: %-18s %-12s %-26s %4.0f g' % tuple(r))
    page(A, info)
    print('checks:', 'all pass' if good else 'SOMETHING FAILED')
    sys.exit(0 if good else 1)
