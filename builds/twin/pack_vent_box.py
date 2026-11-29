"""The vented pack box, as a print (2026-11-22): the tall through-peg box (pack_tall.py) with the least-loaded 75 % of its diamond windows open,
as the vented box's sim chose them (pack_vent.py, 2026-11-20). Supersedes the solid tall box (not printed).

Zach, 2026-11-22: "heat vents should be going on the parts please", "we should have a good idea from our simulations what a decent heat vent is
going to be like". The sim (out/pack_vent.json, voxel 0.75, pyamg on the CPU) read the g the robot can take before the printed wall reaches
25 MPa, the box screwed to a rigid floor with a 300 g pack (a guess) in it:
    solid          weakest 48.6 g (stopped going +x: the end wall by the lead slot)
    75 % open      weakest 46.4 g (the same spot): 138 of 184 windows, the walls 31 % open
    all open       weakest 41.1 g (kicked from the side: the long wall through its windows)
Up to 75 % the end wall by the slot sets the limit, not the windows; past it the windows do. So 75 %.

Everything else is pack_tall.py's, unchanged: 138 inside, rim 53.7 (2.6 over the pack for today's clips), four M3 x 8 through the end peg
spots into nuts, head pockets on tree supports, his printed 11-15 top on four M3 x 12, no snap ridges.

    python builds/twin/pack_vent_box.py [slice]

Frame: pack_through.py's. * = picked.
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
import pack_stack as PS
import pack_tall as PT            # sets the tall box's numbers on pack_through
T = PT.T
import pack_vent as PV
import hole_walls as HW
import overhangs as OH

FRAC = 0.75                       # * the sim's pick: the most windows before they, not the end wall, set the limit
SWEEP = os.path.join(config.TWIN_OUT, 'pack_vent.json')

# ---- the top's head pockets (Zach 2026-11-22: "Head pockets"; top screws stay in plastic, "lets run it in the plastic for now")
# A 6.4 pocket keeps 1.0 of wall only if the corner screws move in from the post's edges and the posts grow: 6.2 -> 8.5. His 11-15 top no
# longer fits, so a new top prints with the box.
TOP_CB = 1.9                      # * the head 0.25 under the top's face
TOP_SCREW = 10.0                  # his M3 x 10: sunk 1.9 leaves 8.9 of thread in the 11.0 pilot (an M3 x 12 would reach 10.9)
OLD = dict(POST=T.POST, PX=T.PX, PY=T.PY)
T.POST = 8.5                      # * the corner posts, square
T.PX = T.OX - T.CB_D / 2 - 1.0 - 0.05          # 66.75
T.PY = T.B_ / 2 + T.PC.PILOT / 2 + 1.4 + 0.05  # 16.0: the pilot's 1.4 of wall just clear of the pack
V_ROOM = T.OX - T.POST - 2.5      # the windows keep the sim's 2.5 off the bigger posts


def chosen():
    d = json.load(open(SWEEP))
    des = next(x for x in d['designs'] if abs(x['frac'] - FRAC) < 1e-9)
    assert abs(d['P'] - PV.P) < 1e-9 and abs(d['DIA'] - PV.DIA) < 1e-9, 'the sweep was run on other windows'
    return [tuple(w) for w in des['open']], des, d


def build():
    A = T.build()
    A['box'] = PV.vented(kept())
    A['top'] = top()
    A['tscrews'] = T.PC.union(T.PC.screw(x, y, T.TOP_Z0 + BX.LID_T - TOP_CB, TOP_SCREW) for x, y in T.corners())
    return A


def kept():
    sel, _, _ = chosen()
    return [(int(s), x, z) for s, x, z in sel if abs(x) + PV.DIA / 2 <= V_ROOM]


def top():
    z1 = T.TOP_Z0 + BX.LID_T
    Tp = T.top()
    for x, y in T.corners():
        Tp = Tp.cut(cyl(T.CB_D, z1 - TOP_CB, z1 + 1.0, x, y))
    return Tp


def flip_stl(w, name):
    f = w.rotate((0, 0, 0), (1, 0, 0), 180)
    f = f.translate((0, 0, -f.val().BoundingBox().zmin))
    p = os.path.join(BX.PRINT if name.startswith('pack_box') else config.TWIN_OUT, name + '.stl')
    write_stl(f.val().wrapped, p, lin=0.02, ang=0.2)
    return p


def check(A):
    ok = PT.check(A)

    def line(what, good, got=''):
        nonlocal ok
        ok &= bool(good)
        print('  %-80s %s %s' % (what, got, 'ok' if good else 'FAIL'))
    sel, des, d = chosen()
    solid = T.box(T.SCREWS, skin=False)
    print('--- the top: heads sunk %.1f, M3 x %.0f' % (TOP_CB, TOP_SCREW))
    thread = TOP_SCREW - (BX.LID_T - TOP_CB)
    line('%.1f of thread in the %.1f pilot (the 11-15 top: 9.0)' % (thread, T.PC.PILOT_DEEP), 8.0 <= thread <= T.PC.PILOT_DEEP - 0.5)
    z1 = T.TOP_Z0 + BX.LID_T
    ok &= not HW.walls(A['top'], [(x, y, T.CB_D, z1 - TOP_CB, z1) for x, y in T.corners()], 'top: the head pockets', mouth=0.0)
    ok &= not HW.walls(A['top'], [(x, y, T.CLEAR, T.TOP_Z0, z1 - TOP_CB) for x, y in T.corners()], 'top: the 3.5 holes under them', mouth=0.0)
    ox, oy = T.OX - OLD['POST'] / 2, OLD['PY']
    bad = HW.walls(A['top'].cut(cyl(T.CB_D, z1 - TOP_CB, z1 + 1, ox, oy)), [(ox, oy, T.CB_D, z1 - TOP_CB, z1)], 'control: a pocket at the 11-15 screw spot', mouth=0.0)
    line('control: a pocket where the 11-15 screws were breaks out of the top', bool(bad))
    print('  the box is %.1f x %.1f at its posts (the 11-15 box: %.1f wide)' % (2 * T.OX, 2 * (T.B_ / 2 + T.POST), 2 * (T.B_ / 2 + OLD['POST'])))
    print('--- the vents (the least-loaded %d %% in the sim)' % round(100 * FRAC))
    print('  %d of the %d windows kept (any within 2.5 of the bigger posts are dropped)' % (len(kept()), len(sel)))
    print('  %d of %d windows open, %.0f mm2, %.0f %% of the long walls; the sim: weakest %.1f g open, %.1f g solid' %
          (len(sel), d['n_sites'], des['area'], 100 * des['area'] / d['wall_area'],
           min(c['g_crack'] for c in des['cases'].values()), min(c['g_crack'] for c in d['designs'][0]['cases'].values())))
    gone = solid.val().Volume() - A['box'].val().Volume()
    n = len(kept())
    line('the windows take %.1f cm3 out of the box (each %.1f mm2 x 2.0 wall = %.1f cm3 in all)' % (gone / 1000, PV.DIA ** 2 / 2, n * PV.DIA ** 2 / 2 * BX.T_W / 1000),
         abs(gone - n * PV.DIA ** 2 / 2 * BX.T_W) < 0.05 * gone)
    z1 = FLOOR + T.RIM
    ok &= not HW.walls(A['box'], [(x, y, T.PC.PILOT, z1 - T.PC.PILOT_DEEP, z1) for x, y in T.corners()], 'box: the corner posts\' 3.1 pilots, vented', wall=1.4, mouth=0.0)
    ok &= not HW.walls(A['box'], [(x, y, T.CB_D, FLOOR + T.LIP, FLOOR + T.BOT) for x, y in T.SCREWS], 'box: the head pockets, vented', mouth=0.0)
    v = vol(A['box'], rect(-T.A_ / 2, T.A_ / 2, -T.B_ / 2, T.B_ / 2, FLOOR, FLOOR + T.BOT)) - vol(solid, rect(-T.A_ / 2, T.A_ / 2, -T.B_ / 2, T.B_ / 2, FLOOR, FLOOR + T.BOT))
    line('the box floor is untouched by the windows', abs(v) < 1e-3, '%.3f mm3' % v)
    # printed mouth down: the diamonds add nothing flat facing down; a square window in their place does (the control)
    wall = lambda path: [o for o in OH.patches(path) if abs(o['xy'][1]) > T.B_ / 2 - 1]
    base = len(wall(flip_stl(solid, 'pack_vent_box_solid_ctl')))
    got = len(wall(flip_stl(A['box'], 'pack_vent_box_ctl')))
    sq = len(wall(flip_stl(solid.cut(rect(-3.5, 3.5, -T.OY - 1, -T.B_ / 2 + 0.5, 25.0, 32.0)), 'pack_vent_box_square_ctl')))
    line('the diamonds add nothing flat facing down to the walls (square control: %d more)' % (sq - base), got == base and sq > base, '%d, as the solid box' % got)
    return ok


def export(A):
    pt = flip_stl(A['top'], 'pack_box_vent_top')
    print('  pack_box_vent_top %s; overhangs: %s' % (health(pt)[1], '; '.join('z %.1f at (%.0f, %.0f) %.1f mm2' % (o['z'], o['xy'][0], o['xy'][1], o['hang']) for o in OH.report(pt, quiet=True)) or 'none'))
    p = flip_stl(A['box'], 'pack_box_vent')
    h_ok, msg = health(p)
    bad = OH.report(p, quiet=True)
    print('  pack_box_vent %s %s' % ('ok ' if h_ok else 'BAD', msg))
    print('    overhangs (the floor bridge and the 4 pockets, on supports): %s' % '; '.join('z %.1f at (%.0f, %.0f) %.1f mm2' % (o['z'], o['xy'][0], o['xy'][1], o['hang']) for o in bad))
    return bool(h_ok), (p, pt)


def slice_box(ps):
    r = subprocess.run([sys.executable, os.path.join(config.REPO, 'tools', 'orca.py'), *ps, '--draft',
                        '--set', 'enable_support=1', '--set', 'support_on_build_plate_only=1',
                        '--set', 'brim_type=outer_only', *PS.GRIP, '--name', 'pack_box_vent_top'], capture_output=True, text=True)
    print(r.stdout.strip()[-400:] or r.stderr[-800:])
    m = re.search(r'^\s+(.+?), ([\d.]+) g,', r.stdout, re.M)
    return dict(time=m.group(1).strip(), g=float(m.group(2))) if m else {}


def page(A, info):
    half = rect(-200, 200, -200, 0, -50, 200)
    COL = dict(strip=0x8fa3b8, box=0xe0b35c, fscrews=0x55585e, nuts=0x8a8d93, pack=0x4a78b5, under=0xd9604a, top=0x5fb3a1, tscrews=0x55585e)
    NAME = dict(strip='Floor (a piece of the real one)', box='Vented pack box', fscrews='4 floor screws, M3 x 8', nuts='4 nuts under the floor', pack='Your pack, 47.4 tall',
                under='2 TPU clips', top='New top', tscrews='4 corner screws, M3 x 10, heads sunk')
    items = []
    for k in ('strip', 'box', 'fscrews', 'nuts', 'pack', 'under', 'top', 'tscrews'):
        for cut, w in (((True, A[k].cut(half)), (False, A[k])) if k in ('box', 'top') else ((None, A[k]),)):
            V, F = mesh_of(w, 0.05)
            items.append(dict(k=k, name=NAME[k], color=COL[k], cut=cut, v=base64.b64encode(V.tobytes()).decode(), f=base64.b64encode(F.tobytes()).decode()))
    sel, des, d = chosen()
    meta = dict(info=info, long=2 * T.OX, wide=2 * (T.B_ / 2 + T.POST), tall=T.RIM + BX.LID_T, n=len(kept()))
    html = open(os.path.join(HERE, 'pack_vent_box_view_template.html'), encoding='utf-8').read().replace('/*DATA*/', 'window.PARTS=' + json.dumps(items) + ';window.META=' + json.dumps(meta) + ';')
    p = os.path.join(config.TWIN_OUT, 'pack_vent_box_view.html')
    open(p, 'w', encoding='utf-8').write(html)
    print('wrote %s (%.1f MB)' % (p, len(html) / 1e6))


if __name__ == '__main__':
    A = build()
    good = check(A)
    g2, p = export(A); good &= g2
    ip = os.path.join(config.TWIN_OUT, 'pack_vent_box_info.json')
    info = slice_box(p) if 'slice' in sys.argv[1:] else (json.load(open(ip)) if os.path.exists(ip) else {})
    json.dump(info, open(ip, 'w'))
    if os.path.exists(os.path.join(HERE, 'pack_vent_box_view_template.html')):
        page(A, info)
    print('checks:', 'all pass' if good else 'SOMETHING FAILED')
    sys.exit(0 if good else 1)
