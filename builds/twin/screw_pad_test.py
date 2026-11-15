"""Screw pads: does an M3 he owns hold a box down by threading into a pad under the floor? (2026-11-14, night)

Zach's calls tonight:
  - each box held to the floor by a screw, not by the brain box's lid or a strap: "what about the inside of the peg having a lip a
    screw could be put through". The screw goes in from inside the box (the part lifted out), down through a hollow peg.
  - "test with what we have now today": his M3 x 8, 10, 12 button heads, no nuts (an M3 kit with nuts comes 2026-11-20). So the
    screw cuts its own thread in a 3.1 hole, as on his screw plate, in a pad under the floor.

The requirement (design-part step 1). The robot needs each box held to the floor through drops and a kick, upright and upside down,
taken out from above. What would kill it: the thread strips in a short pad, the hollow peg's thin wall splits, the head pulls through
the lip. The bench test: screw each coupon down by hand, then pull and twist it off by hand; note which hold and which strip.

Four stations on one floor strip, each with its own coupon (a 22 x 22 piece of box floor, 2.0 thick):
  B8, B10, B12  his idea: a hollow 6 mm peg in a 6.3 hole, the screw through it into the pad. Thread only in the pad: 3.4, 5.4, 7.4
  A8            the screw through a plain hole beside the peg spot, threading the floor and the pad: 6.0 of thread on an M3 x 8
Edge notches count the station: 1 = B8, 2 = B10, 3 = B12, 4 = A8.

    python builds/twin/screw_pad_test.py [slice]

Frame: z up from the floor's underside; the floor is z 0..2.6, the pads hang under it, the coupons sit on it. * = picked.
"""
import base64, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import cadquery as cq
import config
from export import write_stl, health
from peg_test import rect, cyl, vol, FLOOR, mesh_of
import part_boxes as BX
import pack_stack as PS

BOT = BX.BOTTOM                 # 2.0, the box's floor: the lip under the screw head
PILOT, CLEAR = PS.PILOT, PS.CLEAR   # 3.1 tap, 3.5 pass: his screw plate
HEAD_D, HEAD_H = 5.7, 1.65      # ISO 7380 M3 (Xem Studio sheet; his memory note reads the same ~5.7 x 1.65). Not calipered
PEG_D, PEG_HOLE = 6.0, 6.3      # * the hollow peg and its hole: peg_test's 6 mm peg and 6.3 hole
PEG_LONG = FLOOR - 0.2          # the peg stops 0.2 short of the floor's underside, as every peg
PAD_D = 8.0                     # * 2.45 of wall round the 3.1 pilot (the screw plate's posts had 1.55)
TIP_ROOM = 0.5                  # * the pad runs this far past the screw's tip
COUPON = 22.0                   # *
PITCH = 28.0                    # * station spacing
W = 30.0                        # * the strip across
STATIONS = [('B8', 8.0, True), ('B10', 10.0, True), ('B12', 12.0, True), ('A8', 8.0, False)]


def xs():
    return [(i - 1.5) * PITCH for i in range(len(STATIONS))]


def pad_h(L):
    return L - (BOT + FLOOR) + TIP_ROOM          # the tip ends TIP_ROOM above the pad's bottom


def thread(L, hollow):
    """mm of screw in a 3.1 pilot: the pad only (hollow peg), or the floor and the pad (plain hole)"""
    return (L - BOT - FLOOR) + (0.0 if hollow else FLOOR)


def floor(peg_hole=PEG_HOLE):
    F = rect(-2 * PITCH, 2 * PITCH, -W / 2, W / 2, 0.0, FLOOR).edges('|Z').fillet(4.0)
    for x, (name, L, hollow) in zip(xs(), STATIONS):
        F = F.union(cyl(PAD_D, -pad_h(L), 0.5, x, 0.0))
    for x, (name, L, hollow) in zip(xs(), STATIONS):
        F = F.cut(cyl(PILOT, -pad_h(L) - 1.0, FLOOR + 1.0, x, 0.0))
        if hollow:
            F = F.cut(cyl(peg_hole, 0.0, FLOOR + 1.0, x, 0.0))
    for i, x in enumerate(xs()):                 # notches on the +y edge: 1, 2, 3, 4
        for k in range(i + 1):
            F = F.cut(rect(x - 6 + k * 3.2, x - 4.6 + k * 3.2, W / 2 - 1.2, W / 2 + 1.0, -1.0, FLOOR + 1.0))
    return F


def coupon(x, hollow, peg_d=PEG_D):
    C = rect(x - COUPON / 2, x + COUPON / 2, -COUPON / 2, COUPON / 2, FLOOR, FLOOR + BOT).edges('|Z').fillet(3.0)
    if hollow:
        C = C.union(cyl(peg_d, FLOOR - PEG_LONG, FLOOR + 0.5, x, 0.0).faces('<Z').chamfer(0.4))
    return C.cut(cyl(CLEAR, FLOOR - PEG_LONG - 1.0, FLOOR + BOT + 1.0, x, 0.0))


def screw(x, L):
    top = FLOOR + BOT
    return cyl(3.0, top - L, top, x, 0.0).union(cyl(HEAD_D, top, top + HEAD_H, x, 0.0))


def build():
    A = dict(floor=floor())
    A['coupons'] = None
    A['screws'] = None
    for x, (name, L, hollow) in zip(xs(), STATIONS):
        c, s = coupon(x, hollow), screw(x, L)
        A['coupons'] = c if A['coupons'] is None else A['coupons'].union(c)
        A['screws'] = s if A['screws'] is None else A['screws'].union(s)
    return A


def check(A):
    ok = True

    def line(what, good, got=''):
        nonlocal ok
        ok &= bool(good)
        print('  %-74s %s %s' % (what, got, 'ok' if good else 'FAIL'))
    print('--- seated')
    v = vol(A['floor'], A['coupons']); line('the coupons sit on the floor, pegs in their holes', v < 1e-3, '%.3f mm3' % v)
    v = vol(A['coupons'], A['screws']); line('the screws pass the coupons (3.5 holes)', v < 1e-3, '%.3f mm3' % v)
    for x, (name, L, hollow) in zip(xs(), STATIONS):
        s = screw(x, L)
        cut = vol(A['floor'], s)                                    # the screw's 3.0 in the 3.1 pilot: nothing, as modelled
        tip = FLOOR + BOT - L
        line('%s: M3 x %.0f, tip %.1f above the pad\'s bottom, %.1f of thread%s' % (name, L, tip + pad_h(L), thread(L, hollow),
             ' (the pad only)' if hollow else ' (floor and pad)'), cut < 1e-3 and abs(tip + pad_h(L) - TIP_ROOM) < 1e-6, '')
    print('--- controls')
    v = vol(floor(peg_hole=5.9), A['coupons']); line('control: a 5.9 hole meets the 6.0 peg', v > 1, '%.1f mm3' % v)
    v = vol(A['floor'], screw(xs()[0], 8.0 + 2 * TIP_ROOM)); line('control: an M3 x 9 at B8 pokes out of its pad', vol(screw(xs()[0], 9.0), rect(-200, 200, -50, 50, -50, -pad_h(8.0))) > 1, '')
    wall = (PEG_D - CLEAR) / 2
    line('the hollow peg\'s wall %.2f (a 4.6 peg would leave 0.55)' % wall, wall >= 1.2, '')
    return ok


def printed(A):
    flip = lambda w: w.rotate((0, 0, 0), (1, 0, 0), 180)
    out = dict(screw_pad_floor=flip(A['floor']))                    # floor top down, pads up
    for x, (name, L, hollow) in zip(xs(), STATIONS):                  # each coupon its own file (one body each), top down, peg up
        out['screw_pad_coupon_%s' % name] = flip(coupon(x, hollow))
    return out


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
    r = subprocess.run([sys.executable, os.path.join(config.REPO, 'tools', 'orca.py'), *paths.values(), '--draft',
                        '--set', 'enable_support=1', '--set', 'brim_type=outer_only', *PS.GRIP, '--name', 'screw_pad_test',
                        '--out', os.path.join(config.TWIN_OUT, 'grid', 'gcode')], capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr[-800:])
    m = re.search(r'^\s+(.+?), ([\d.]+) g,', r.stdout, re.M)
    return dict(plate=dict(time=m.group(1).strip(), g=float(m.group(2)))) if m else {}


def page(A, info):
    COL = dict(floor=0x8fa3b8, coupons=0xe0b35c, screws=0x55585e)
    NAME = dict(floor='Floor strip with pads', coupons='4 box-floor coupons', screws='Your M3 screws')
    parts = []
    for i, k in enumerate(('floor', 'coupons', 'screws')):
        V, F = mesh_of(A[k], 0.03)
        parts.append(dict(k=k, name=NAME[k], color=COL[k], step=i, v=base64.b64encode(V.tobytes()).decode(), f=base64.b64encode(F.tobytes()).decode()))
    meta = dict(info=info, st=[dict(n=n, L=L, hollow=h, pad=pad_h(L), thread=thread(L, h)) for n, L, h in STATIONS])
    html = open(os.path.join(HERE, 'screw_pad_test_view_template.html'), encoding='utf-8').read().replace('/*DATA*/', 'window.PARTS=' + json.dumps(parts) + ';window.META=' + json.dumps(meta) + ';')
    p = os.path.join(config.TWIN_OUT, 'screw_pad_test_view.html')
    open(p, 'w', encoding='utf-8').write(html)
    print('wrote %s (%.1f MB)' % (p, len(html) / 1e6))


if __name__ == '__main__':
    A = build()
    good = check(A)
    g2, paths = export(A); good &= g2
    info = slice_all(paths) if 'slice' in sys.argv[1:] else {}
    if os.path.exists(os.path.join(HERE, 'screw_pad_test_view_template.html')):
        page(A, info)
    print('checks:', 'all pass' if good else 'SOMETHING FAILED')
    sys.exit(0 if good else 1)
