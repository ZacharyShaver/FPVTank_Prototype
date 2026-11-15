"""A floor patch that straps the pack box down: slots through the floor, the strap under it (2026-11-14, night).

Zach's calls tonight:
  - each box held down by a strap, not by the brain box's lid ("the lids have to essentially be held on by pressure ... a lot of lids
    that arent covered by anything"), and not by screws through the box's floor (nothing can reach them under the part).
  - "loops should not be part of the floor ... they stick up out of the floor and it complicates the print a lot. sticking up means no
    part go there". So the floor's top stays flat: the strap goes down a slot beside the box, under the floor, up a slot on the other side.
  - the space under the floor: it prints open. The patch prints top face down, its rails standing up, so the lane between them is an
    open groove and nothing overhangs; the body (here the bench) closes it.

The requirement (design-part step 1). The robot needs each box held to the floor through drops and a hard kick, upright and upside
down, swappable by hand, with nothing standing up out of the floor. What would kill it: the strap slips along the box, the box lifts
past the pegs, the slot cuts the strap, the strap can't be threaded. The bench test: the pack box (11-14, 140 long) strapped on this
patch, then the walled bay's drops and kick, then upside down and shaken.

    python builds/twin/strap_patch.py          # builds, checks with controls, STL in builds/twin/out/print/, builds/twin/out/strap_patch_view.html
    python builds/twin/strap_patch.py slice    # the same, and slices

Frame: pack_stack.py's: x along the pack, y across, z up from the floor's underside (the body is at z = -LANE_H). * = picked.
"""
import base64, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import config
from export import write_stl, health
from peg_test import rect, vol, FLOOR, mesh_of
import part_boxes as BX
import pack_stack as PS

STRAP_W, STRAP_T = 20.0, 2.0   # * the bought strap's 20 wide (sim/gauges/SHOPPING.md); 2.0 thick a guess. His stand-in: not measured
SLOT_CLEAR = 1.0               # * slot over the strap, each way in all: 21 x 3
LANE_H = STRAP_T + 1.0         # * the gap under the floor: the strap and 1 to spare
STRAP_X = 15.0                 # * the strap's centre along the box: on a cell-centre line, so no peg hole opens into its lane
RAIL_W = 4.0                   # * the rails either side of the lane, and at the patch's ends, that hold the floor off the body
END = 4.0                      # * the patch past the box at each end
GAP = 0.5                      # * the slot's inner edge off the box's side wall

SW, ST = STRAP_W + SLOT_CLEAR, STRAP_T + SLOT_CLEAR
LX = (STRAP_X - SW / 2, STRAP_X + SW / 2)                     # the slot and the lane along x
SY0 = PS.OY + GAP                                              # the slot's inner edge across y
HX, HY = PS.OX + END, SY0 + ST + 4.0                           # the patch, half


def patch(slots=True, lane=True):
    """the floor strip with the box's peg holes and two strap slots; rails under it. slots/lane False: the controls"""
    F = rect(-HX, HX, -HY, HY, 0.0, FLOOR)
    rails = [(-HX, -HX + RAIL_W), (HX - RAIL_W, HX)]
    rails += [(LX[0] - RAIL_W, LX[0]), (LX[1], LX[1] + RAIL_W)] if lane else [(LX[0] - RAIL_W, LX[1] + RAIL_W)]
    rails += [(-STRAP_X - RAIL_W / 2, -STRAP_X + RAIL_W / 2)]   # one under the other half, so the floor can't sag there
    for x0, x1 in rails:
        F = F.union(rect(x0, x1, -HY, HY, -LANE_H, 0.5))
    for x, y in BX.PACK_PEGS:                                   # holes after the union: one solid, no shared faces
        F = BX.through(F, x, y, -LANE_H, FLOOR)
    if slots:
        for s in (-1, 1):
            F = F.cut(rect(*LX, *sorted((s * SY0, s * (SY0 + ST))), -LANE_H - 1.0, FLOOR + 1.0))
    return F


def top_z():
    return PS.pack_top().val().BoundingBox().zmax


def strap(t=STRAP_T):
    """the strap as a loop: under the floor in the lane, up both slots, over the box's top. Its centre line runs mid-slot"""
    zb, zt = -LANE_H + 0.5, top_z() + 0.2
    yc = SY0 + ST / 2
    parts = [rect(*LX_in(), -yc - t / 2, yc + t / 2, zb, zb + t),                       # under the floor
             rect(*LX_in(), -yc - t / 2, yc + t / 2, zt, zt + t)]                        # over the top
    for s in (-1, 1):
        parts.append(rect(*LX_in(), *sorted((s * (yc - t / 2), s * (yc + t / 2))), zb, zt + t))
    S = parts[0]
    for p in parts[1:]:
        S = S.union(p)
    return S


def LX_in():
    return (STRAP_X - STRAP_W / 2, STRAP_X + STRAP_W / 2)


def body():
    return rect(-HX - 10, HX + 10, -HY - 10, HY + 10, -LANE_H - 3.0, -LANE_H)


def build():
    return dict(body=body(), patch=patch(), box=PS.pack_box(), pack=PS.pack_solid(), top=PS.pack_top(), strap=strap())


def length():
    """the strap's centre line round the loop, and with 25 to fold back and stick"""
    yc = SY0 + ST / 2
    h = (top_z() + 0.2 + STRAP_T / 2) - (-LANE_H + 0.5 + STRAP_T / 2)
    return 2 * (2 * yc) + 2 * h


def check(A):
    ok = True

    def line(what, good, got=''):
        nonlocal ok
        ok &= bool(good)
        print('  %-72s %s %s' % (what, got, 'ok' if good else 'FAIL'))
    print('--- seated')
    for a, b in (('patch', 'box'), ('patch', 'pack'), ('strap', 'patch'), ('strap', 'box'), ('strap', 'top'), ('strap', 'pack'), ('patch', 'body'), ('strap', 'body')):
        v = vol(A[a], A[b]); line('the %s clears the %s' % (a, b), v < 1e-3, '%.3f mm3' % v)
    v = vol(rect(-HX, HX, -HY, HY, -LANE_H - 0.01, -LANE_H + 0.01), A['patch']); line('the rails stand on the body', v > 1, '%.1f mm3' % v)
    v = vol(rect(-HX, HX, -HY, HY, FLOOR, 60), A['patch']); line('nothing stands up out of the floor\'s top (his rule)', v < 1e-3, '%.3f mm3' % v)
    print('--- controls')
    v = vol(strap(), patch(slots=False)); line('control: no slots, the strap goes through the floor', v > 1, '%.1f mm3' % v)
    v = vol(strap(), patch(lane=False)); line('control: no lane, the strap goes through a rail', v > 1, '%.1f mm3' % v)
    v = vol(strap(STRAP_T + 1.2), A['patch']); line('control: a strap 1.2 thicker meets the slot', v > 1, '%.1f mm3' % v)
    for x, y in BX.PACK_PEGS:
        if LX[0] - 2.55 < x < LX[1] + 2.55:
            line('a peg hole opens into the lane at x %.0f' % x, False)
    L = length()
    print('  note: the loop takes %.0f, %.0f with 25 to stick: %s the bought 200 strap' % (L, L + 25, 'within' if L + 25 <= 200 else 'MORE THAN'))
    return ok


def printed(A):
    return dict(strap_patch=A['patch'].rotate((0, 0, 0), (1, 0, 0), 180))    # top face down: the rails stand up, the lane is open


def export(A):
    good, paths = True, {}
    for k, w in printed(A).items():
        w = w.translate((0, 0, -w.val().BoundingBox().zmin))
        p = os.path.join(BX.PRINT, '%s.stl' % k)
        write_stl(w.val().wrapped, p, lin=0.02, ang=0.2)
        h_ok, msg = health(p); good &= bool(h_ok)
        b = w.val().BoundingBox()
        print('  %-13s %6.1f x %5.1f x %5.1f  %s %s' % (k, b.xlen, b.ylen, b.zlen, 'ok ' if h_ok else 'BAD', msg))
        paths[k] = p
    return good, paths


def slice_all(paths):
    r = subprocess.run([sys.executable, os.path.join(config.REPO, 'tools', 'orca.py'), paths['strap_patch'], '--draft', '--set', 'enable_support=0',
                        '--set', 'brim_type=outer_only', *PS.GRIP, '--name', 'strap_patch_grip', '--out', os.path.join(config.TWIN_OUT, 'grid', 'gcode')],
                       capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr[-800:])
    import re
    m = re.search(r'^\s+(.+?), ([\d.]+) g,', r.stdout, re.M)
    return dict(strap_patch=dict(time=m.group(1).strip(), g=float(m.group(2)))) if m else {}


def page(A, info):
    COL = dict(body=0xb9c4d0, patch=0x8fa3b8, box=0xe0b35c, pack=0x4a78b5, top=0x5fb3a1, strap=0x2b2b2b)
    NAME = dict(body='The body (the bench)', patch='Floor patch', box='Pack box', pack='Your pack', top='Pack top', strap='The strap')
    parts = []
    for i, k in enumerate(('body', 'patch', 'box', 'pack', 'top', 'strap')):
        V, F = mesh_of(A[k], 0.05)
        parts.append(dict(k=k, name=NAME[k], color=COL[k], step=i, v=base64.b64encode(V.tobytes()).decode(), f=base64.b64encode(F.tobytes()).decode()))
    meta = dict(info=info, slot=[SW, ST], lane=LANE_H, x=STRAP_X, len=length(), strap=[STRAP_W, STRAP_T])
    html = open(os.path.join(HERE, 'strap_patch_view_template.html'), encoding='utf-8').read().replace('/*DATA*/', 'window.PARTS=' + json.dumps(parts) + ';window.META=' + json.dumps(meta) + ';')
    p = os.path.join(config.TWIN_OUT, 'strap_patch_view.html')
    open(p, 'w', encoding='utf-8').write(html)
    print('wrote %s (%.1f MB)' % (p, len(html) / 1e6))


if __name__ == '__main__':
    A = build()
    good = check(A)
    g2, paths = export(A); good &= g2
    info = slice_all(paths) if 'slice' in sys.argv[1:] else {}
    if os.path.exists(os.path.join(HERE, 'strap_patch_view_template.html')):
        page(A, info)
    print('checks:', 'all pass' if good else 'SOMETHING FAILED')
    sys.exit(0 if good else 1)
