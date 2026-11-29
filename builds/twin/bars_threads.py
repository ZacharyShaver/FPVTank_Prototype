"""Bars and threads: how strong is Zach's printed PLA across and along its layers, and how many times does an M3 thread in it
survive being screwed in and out? (2026-11-21)

Zach picked "A: bars + screws" from the reuse survey (research/existing-tools/next_test_pick.html, "Two Bench Tests").

The requirement (design-part step 1). The stress sim (sim/gauges/fem.py, builds/twin/pack_vent.py) cracks PLA at one guessed
25 MPa in every direction; published PLA reads about 50-60 along the printed lines and 17-40 across the layers, and a standing post
snapped in a drop (L27). Threads cut into PLA loosen with reuse (L29); nobody has published how fast. The robot needs both numbers
for its own printer and filament. The bench test, the test itself:
  bars    clamp the block flat on the bench edge, hang a load from the V groove 30 mm out, add load until the bar snaps, note the
          load and where it broke. Lying bars bend along their lines; standing bars bend across their layers at the root.
          A third set, standing, printed 30 deg C colder, is the negative control: it must break clearly weaker, or the test
          can't see layer adhesion at all.
  threads screw an M3 x 10 button head in until snug, then out, and count, until the hole spins without tightening. Holes
          2.9 to 3.3 (his screw plate's tap fit was 3.1, its biggest), one row printed upright as his plate's, one on its side,
          which has never been tested.

    python builds/twin/bars_threads.py           # build, check, write out/print/bars_threads_*.stl and the page

Stress at the root from a load F (N) at the groove: 6 F L / (b h^2) = 0.833 F MPa for a 6 x 6 bar at L 30. So 25 MPa is about
3 kg hung on, 50 MPa about 6 kg, 17 MPa about 2 kg: a luggage scale, a jug or a bucket of water all reach it.
Frame: the block x -20..0, the bar from x 0 out along +x, z up as the lying coupon prints. * = picked.
"""
import base64, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import numpy as np
import cadquery as cq
import config
from export import write_stl, health
from peg_test import rect, cyl, vol, mesh_of
import hole_walls as HW

# ---- the bars
BAR = 6.0                       # * square section: breaks between 2 and 8 kg hung on (above)
ARM = 30.0                      # * root to the groove's centre: the lever
TIP = 6.0                       # * bar past the groove
GROOVE_D = 1.0                  # * V groove for a string loop or a scale hook, 45 deg flanks: prints without support either way up
BLOCK_L, BLOCK_W, BLOCK_H = 20.0, 20.0, 12.0   # * the block the clamp holds; the bar runs flush with its underside
COLD_NOTCH = 1.5                # * a V notch across the cold coupons' block end, so they can't be mixed up

# ---- the screw ladder
HOLES = [2.9, 3.0, 3.1, 3.2, 3.3]   # * round his tested 3.1 (11-11 screw plate, vertical holes in PLA, 10 mm deep there)
PITCH = 9.0                     # * hole to hole
LAD_L, LAD_W, LAD_H = 46.0, 24.0, 12.0
UP_Y = 5.5                      # the upright row, through the block's 12 height
SIDE_Z, SIDE_DEPTH = 6.0, 12.0  # the sideways row: in from the front face (y = LAD_W), mid-height, 12 deep (an M3 x 10 never bottoms)
TEXT_H, TEXT_D = 3.2, 0.4       # * hole size engraved on top, over the sideways hole: "29" = 2.9

OUT = os.path.join(config.TWIN_OUT, 'print')


def bar_coupon(cold=False):
    """block + bar, as the lying coupon prints (z up). The groove is a V all round the bar."""
    b = rect(-BLOCK_L, 0, -BLOCK_W / 2, BLOCK_W / 2, 0, BLOCK_H)
    b = b.union(rect(-0.5, ARM + TIP, -BAR / 2, BAR / 2, 0, BAR))          # overlaps the block by 0.5: one solid
    g = GROOVE_D
    # four 45 deg V cuts round the bar at x = ARM, each a triangular prism overrunning the bar's width
    for (ax, s) in (('z', 1), ('z', -1), ('y', 1), ('y', -1)):
        if ax == 'z':
            face = BAR if s > 0 else 0.0
            pts = [(ARM - g - 0.2, face + s * 0.2), (ARM + g + 0.2, face + s * 0.2), (ARM, face - s * g)]
            prism = cq.Workplane('XZ').polyline(pts).close().extrude(-(BAR / 2 + 1)).union(
                cq.Workplane('XZ').polyline(pts).close().extrude(BAR / 2 + 1))
        else:
            face = s * BAR / 2
            pts = [(ARM - g - 0.2, face + s * 0.2), (ARM + g + 0.2, face + s * 0.2), (ARM, face - s * g)]
            prism = cq.Workplane('XY').polyline(pts).close().extrude(BAR + 1).translate((0, 0, -0.5))
        b = b.cut(prism)
    if cold:
        pts = [(-COLD_NOTCH, BLOCK_H + 0.2), (COLD_NOTCH, BLOCK_H + 0.2), (0, BLOCK_H - COLD_NOTCH)]
        n = cq.Workplane('XZ').polyline(pts).close().extrude(-(BLOCK_W / 2 + 1)).union(
            cq.Workplane('XZ').polyline(pts).close().extrude(BLOCK_W / 2 + 1)).translate((-BLOCK_L + 4, 0, 0))
        b = b.cut(n)
    return b


def standing(w):
    """turn a coupon so the bar points up: the block's far end (x = -20) on the bed"""
    return w.rotate((0, 0, 0), (0, 1, 0), -90).translate((0, 0, BLOCK_L))


def ladder():
    L = rect(0, LAD_L, 0, LAD_W, 0, LAD_H)
    xs = [5.0 + PITCH * i for i in range(len(HOLES))]
    for x, d in zip(xs, HOLES):
        L = L.cut(cyl(d, -1, LAD_H + 1, x, UP_Y))
        side = cq.Workplane('XZ').workplane(offset=-(LAD_W + 1)).center(x, SIDE_Z).circle(d / 2).extrude(SIDE_DEPTH + 1)
        L = L.cut(side)
        txt = cq.Workplane('XY').workplane(offset=LAD_H - TEXT_D).center(x, LAD_W - 7.0).text(
            '%02d' % round(d * 10), TEXT_H, TEXT_D + 0.5, kind='bold', halign='center', valign='center')
        L = L.cut(txt)
    return L, xs


def plates():
    """the normal plate: 3 lying, 3 standing, the ladder. The cold plate: 3 standing, notched."""
    lying = [bar_coupon().translate((0, 26.0 * i, 0)) for i in range(3)]
    stand = [standing(bar_coupon()).translate((52.0, 26.0 * i, 0)) for i in range(3)]
    lad, xs = ladder()
    lad = lad.translate((-20.0, -40.0, 0))
    cold = [standing(bar_coupon(cold=True)).translate((0.0, 26.0 * i, 0)) for i in range(3)]
    return dict(lying=lying, stand=stand, ladder=lad, cold=cold), xs


def section(w, x):
    """the bar's cross-section area (mm2) at x, from a 0.1 slab"""
    return vol(w, rect(x - 0.05, x + 0.05, -50, 50, -50, 50)) / 0.1


def check(P, xs):
    bad = []
    c = bar_coupon()
    # bar size, groove, one solid
    a_root, a_groove = section(c, 5.0), section(c, ARM)
    print('  bar section mid-arm %.2f mm2 (want %.2f); at the groove %.2f (a V %.1f deep all round)' % (a_root, BAR * BAR, a_groove, GROOVE_D))
    bad += [] if abs(a_root - BAR * BAR) < 0.05 else ['bar section']
    bad += [] if a_groove < 0.6 * BAR * BAR else ['groove not cut']
    n = len(c.solids().vals()); print('  coupon solids: %d' % n); bad += [] if n == 1 else ['coupon not one solid']
    # control for the groove check: an uncut bar must fail it
    plain = rect(-BLOCK_L, 0, -BLOCK_W / 2, BLOCK_W / 2, 0, BLOCK_H).union(rect(-0.5, ARM + TIP, -BAR / 2, BAR / 2, 0, BAR))
    print('  control, no groove: section at the groove %.2f -> %s' % (section(plain, ARM), 'caught' if section(plain, ARM) >= 0.6 * BAR * BAR else 'MISSED'))
    bad += [] if section(plain, ARM) >= 0.6 * BAR * BAR else ['groove control']
    # the standing coupon: the bar's axis is print z, root at z = BLOCK_L
    s = standing(c); bb = s.val().BoundingBox()
    print('  standing coupon: %.1f x %.1f x %.1f, bottom z %.2f' % (bb.xlen, bb.ylen, bb.zlen, bb.zmin))
    bad += [] if abs(bb.zmin) < 1e-6 and abs(bb.zlen - (BLOCK_L + ARM + TIP)) < 0.6 else ['standing not on the bed']
    # cold notch present only on cold coupons
    dv = c.val().Volume() - bar_coupon(cold=True).val().Volume()
    print('  cold notch removes %.1f mm3' % dv); bad += [] if dv > 5 else ['cold notch missing']
    # the ladder's holes keep their walls: upright row as is, sideways row turned so its axis is z
    lad, _ = ladder()
    up = [(x, UP_Y, d, 0.0, LAD_H) for x, d in zip(xs, HOLES)]
    bad += ['upright hole wall'] if HW.walls(lad, up, 'ladder, upright holes', mouth=0.0) else []
    rot = lad.rotate((0, 0, 0), (1, 0, 0), -90)          # (x, y, z) -> (x, z, -y): the sideways holes now run along z
    side = [(x, SIDE_Z, d, -LAD_W, -LAD_W + SIDE_DEPTH) for x, d in zip(xs, HOLES)]
    bad += ['sideways hole wall'] if HW.walls(rot, side, 'ladder, sideways holes', mouth=0.0) else []
    # control: a slot into the 3.3 upright hole must read broken
    slot = lad.cut(rect(xs[-1] - 0.4, xs[-1] + 0.4, UP_Y, LAD_W + 1, 2.0, LAD_H - 2.0))
    ctl = HW.walls(slot, up[-1:], 'control: a slot cut into the 3.3 hole', mouth=0.0, quiet=False)
    bad += [] if ctl else ['hole wall control missed']
    # each hole is really there and the right size: plastic inside the drawn bore must be ~0
    for x, d in zip(xs, HOLES):
        left = vol(lad, cyl(d - 0.02, 0.1, LAD_H - 0.1, x, UP_Y))
        bad += ['hole %.1f not cut' % d] if left > 0.01 else []
    print('  every upright hole clear inside its drawn size: %s' % ('yes' if not any('not cut' in b for b in bad) else 'NO'))
    print('CHECK', 'PASS' if not bad else 'FAIL: ' + ', '.join(bad))
    return bad


def export(P):
    os.makedirs(OUT, exist_ok=True)
    # three prints: the bars solid (100 % infill: they measure the plastic), the ladder at his everyday settings (its threads
    # should wear like a real part's, and his screw plate was printed that way), the cold bars solid at 190 C
    main = P['lying'][0]
    for w in P['lying'][1:] + P['stand']:
        main = main.union(w)
    cold = P['cold'][0]
    for w in P['cold'][1:]:
        cold = cold.union(w)
    out = {}
    for name, w in (('bars_threads_bars', main), ('bars_threads_ladder', P['ladder']), ('bars_threads_cold', cold)):
        p = os.path.join(OUT, name + '.stl'); write_stl(w.val().wrapped, p); out[name] = p
        print('  %s: %s' % (name, health(p)))
    return out


def page(P, xs):
    T = lambda w, c, k, n: dict(k=k, name=n, color=c, **dict(zip(('v', 'f'), [base64.b64encode(a.tobytes()).decode() for a in mesh_of(w, 0.03)])))
    items = [T(w, 0x5fb3a1, 'lying', 'Lying bars') for w in P['lying']]
    items += [T(w, 0xe0b35c, 'stand', 'Standing bars') for w in P['stand']]
    items += [T(P['ladder'], 0x9aa7b4, 'ladder', 'Screw ladder')]
    items += [T(w.translate((110.0, 0, 0)), 0x4a78b5, 'cold', 'Cold standing bars (2nd print)') for w in P['cold']]
    html = open(os.path.join(HERE, 'bars_threads_view_template.html'), encoding='utf-8').read().replace('/*DATA*/', 'window.PARTS=' + json.dumps(items) + ';')
    p = os.path.join(config.TWIN_OUT, 'bars_threads_view.html'); open(p, 'w', encoding='utf-8').write(html)
    print('wrote %s (%.1f MB)' % (p, len(html) / 1e6))
    return p


if __name__ == '__main__':
    P, xs = plates()
    bad = check(P, xs)
    export(P)
    page(P, xs)
    sys.exit(1 if bad else 0)
