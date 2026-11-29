"""The through-peg pack box, taller (2026-11-20). Supersedes the box of pack_through.py (printed 11-15) and the thin clips of pack_clips.py (not printed).

The 11-15 box held: 138 inside "essentially perfect", the four floor screws "wont budge", no rattle. But the pack stands about 1.7 over his
model's 45.7: his caliper read 1.3 from the rim down to the pack (drawn 3.0), so the old clips' 2.1 solid part jammed and bowed the top,
and the top's locating ring (1.5 deep) pressed the pack's edges as well. Zach (2026-11-20): taller boxes "give more room for the nut to sit
under the head there for stacked parts"; "the tpu standoffs we have today gives enough room for them i think. It would be good to maybe find a
screw that fits this perfectly". His M3 nuts: "about 2.2 mm tall. 2.1-2.3 ish".

So: the same box, its rim raised so the gap over the pack suits today's clips; the space under the top holds a stacked part's nut; the
screw is sized to end at the nut. No sacrificial skins (his call 11-15): the four head pockets print on supports instead.
The top, the floor piece, the screws and nuts are unchanged: his printed top fits the taller box (its shape doesn't depend on the rim).

    python builds/twin/pack_tall.py [slice]

Frame: pack_through.py's. * = picked.
"""
import base64, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import numpy as np
import config
from export import write_stl, health
from peg_test import rect, cyl, vol, FLOOR, PITCH
import part_boxes as BX
import spring_stack as SS
import pack_stack as PS
import pack_through as T
import overhangs as OH

OLD_GAP = 1.3                     # his caliper A, 11-15: the 11-15 box's rim down to the pack's top, mid-length
PACK_H = T.RIM - OLD_GAP - T.BOT  # 47.4: the pack's height as it sits, from that reading (his model: 45.7)
CLIP_BODY, CLIP_FREE = 2.1, 3.0   # his caliper C and B of today's clips (B may read low: the jaws press TPU blades; drawn 3.75)
MARGIN = 0.5                      # * the clip's solid part clear of the pack: over 3x the 0.15 it printed off its drawing
GAP = CLIP_BODY + MARGIN          # 2.6 over the pack; today's clips press it 0.4 (more if B read low)
NUT_H = 2.3                       # his M3 nuts, 2.1-2.3: the tall end
SCREW_L = 8.0                     # his M3 x 8 for a stacked part
TAIL_CLEAR = 0.3                  # * the screw's end and the nut stay this far off the pack
STACK_LIP = SCREW_L - BX.LID_T - (GAP - TAIL_CLEAR)   # 2.7: the stacked part's floor under its head, so an M3 x 8 ends at the nut's face
RAISE = GAP - OLD_GAP             # 1.3

# the overrides: pack_through's functions read these module globals at call time
T.PACK = (T.PACK[0], T.PACK[1], PACK_H)
T.RIM = T.BOT + PACK_H + GAP      # 53.7 (was 52.4)
T.TOP_Z0 = FLOOR + T.RIM
T.CG_Z = T.BOT + PACK_H / 2
T.RIDGES = False                  # the wall's snap ridges would sit 0.15 over the real pack, where the top's ring (1.5 deep) meets them by 0.05; the top and clips hold the pack
CLIP_X = list(PS.UNDER_X)         # today's two clips, on the top's holes at x -45 and 45
STACK_AT = [(x, y) for x, y in BX.grid(np.arange(-60.0, 61.0, PITCH)) if x not in CLIP_X]   # the top's holes a stacked part can use


def printed_clip(x):
    """today's clip as he calipered it, under the top: its solid part 2.1, blades to 3.0, on the drawn clip's footprint"""
    body = rect(-SS.CLIP_D / 2, SS.CLIP_D / 2, -SS.CLIP_L / 2, SS.CLIP_L / 2, T.TOP_Z0 - CLIP_BODY, T.TOP_Z0)
    tips = rect(-SS.CLIP_D / 2, SS.CLIP_D / 2, -3.0, 3.0, T.TOP_Z0 - CLIP_FREE, T.TOP_Z0 - CLIP_BODY)
    return body.translate((x, 0, 0)), tips.translate((x, 0, 0))


def stacked(x, y, lip=None):
    """a stacked part's M3 x SCREW_L from above through `lip` of its floor and the top, its nut under the top"""
    lip = STACK_LIP if lip is None else lip
    z_head = T.TOP_Z0 + BX.LID_T + lip
    s = cyl(2.9, z_head - SCREW_L, z_head, x, y)
    nut = rect(x - 3.2, x + 3.2, y - 3.2, y + 3.2, T.TOP_Z0 - NUT_H, T.TOP_Z0)   # its corners, 6.35, as a square: on the safe side
    return s, nut


def check(A):
    ok = T.check(A)

    def line(what, good, got=''):
        nonlocal ok
        ok &= bool(good)
        print('  %-78s %s %s' % (what, got, 'ok' if good else 'FAIL'))
    P = A['pack']
    print('--- the taller box: rim %.1f (was 52.4), %.1f over the pack (his caliper read 1.3 in the old one)' % (T.RIM, GAP))
    for x in CLIP_X:
        body, tips = printed_clip(x)
        line('today\'s clip at x %.0f: its 2.1 solid part clears the pack' % x, vol(body, P) < 1e-6, 'by %.1f' % (GAP - CLIP_BODY))
        line('today\'s clip at x %.0f: its blades (3.0 free) press the pack %.1f' % (x, CLIP_FREE - GAP), vol(tips, P) > 1e-3, '%.1f mm3' % vol(tips, P))
    line('the drawn clips (2.25 solid) clear the pack too', vol(T.PC.union([rect(-SS.CLIP_D / 2 + x, SS.CLIP_D / 2 + x, -SS.CLIP_L / 2, SS.CLIP_L / 2, T.TOP_Z0 - SS.CLIP_BODY, T.TOP_Z0) for x in CLIP_X]), P) < 1e-6, '')
    ring = rect(-T.A_ / 2, T.A_ / 2, -T.B_ / 2, T.B_ / 2, T.TOP_Z0 - BX.PLUG_DEEP, T.TOP_Z0)
    line('the top\'s ring (1.5 deep) clears the pack', vol(A['top'], P) < 1e-6, 'by %.1f' % (GAP - BX.PLUG_DEEP))
    print('--- a stacked part: M3 x %.0f through %.1f of its floor and the 3.0 top, a %.1f nut under the top' % (SCREW_L, STACK_LIP, NUT_H))
    worst = 0.0
    for x, y in STACK_AT:
        s, n = stacked(x, y)
        worst = max(worst, vol(s, P) + vol(n, P) + vol(s, A['under']) + vol(n, A['under']))
    line('at every free hole of the top (%d), the screw and nut clear the pack and clips' % len(STACK_AT), worst < 1e-6, '%.3f mm3' % worst)
    end = T.TOP_Z0 + BX.LID_T + STACK_LIP - SCREW_L
    line('the screw ends %.1f under the top, the nut %.1f: the thread fills the nut' % (T.TOP_Z0 - end, NUT_H), T.TOP_Z0 - end >= NUT_H - 0.25, '')
    line('the screw\'s end is %.1f off the pack' % (end - (FLOOR + T.BOT + PACK_H)), end - (FLOOR + T.BOT + PACK_H) >= TAIL_CLEAR - 1e-9, '')
    print('--- controls')
    old_top = FLOOR + T.BOT + PACK_H + OLD_GAP
    v = vol(rect(-SS.CLIP_D / 2 + 45, SS.CLIP_D / 2 + 45, -SS.CLIP_L / 2, SS.CLIP_L / 2, old_top - CLIP_BODY, old_top), P)
    line('control: in the 11-15 box, today\'s clip jams its solid part into the pack (the bow)', v > 1, '%.0f mm3' % v)
    v = vol(rect(-T.A_ / 2, T.A_ / 2, -T.B_ / 2, T.B_ / 2, old_top - BX.PLUG_DEEP, old_top).cut(rect(-T.A_ / 2 + BX.LID_FIT + BX.PLUG_W, T.A_ / 2 - BX.LID_FIT - BX.PLUG_W, -T.B_ / 2 + BX.LID_FIT + BX.PLUG_W, T.B_ / 2 - BX.LID_FIT - BX.PLUG_W, 0, 200)), P)
    line('control: in the 11-15 box, the top\'s ring pressed the pack\'s edges too', v > 0.1, '%.1f mm3' % v)
    s, n = stacked(-30.0, 7.5, lip=1.8)
    v = vol(s, P); line('control: an M3 x 8 through a 1.8 floor (this box\'s own lip) reaches the pack', v > 1e-3, '%.1f mm3' % v)
    s, n = stacked(-30.0, 7.5, lip=STACK_LIP - 0.5)
    v = vol(s, P); line('control: 0.5 less floor in the stacked part and the screw touches the pack', v > 1e-3, '%.2f mm3' % v)
    return ok


def printed(A):
    flip = lambda w: w.rotate((0, 0, 0), (1, 0, 0), 180)
    return dict(pack_box_tall=flip(T.box(T.SCREWS, skin=False)))   # mouth down, as before; no skins: the pockets go on supports


def export(A):
    good, paths = True, {}
    for k, w in printed(A).items():
        w = w.translate((0, 0, -w.val().BoundingBox().zmin))
        p = os.path.join(BX.PRINT, '%s.stl' % k)
        write_stl(w.val().wrapped, p, lin=0.02, ang=0.2)
        h_ok, msg = health(p)
        good &= bool(h_ok)
        bad = OH.report(p, quiet=True)
        b = w.val().BoundingBox()
        print('  %-14s %6.1f x %5.1f x %5.1f  %s %s' % (k, b.xlen, b.ylen, b.zlen, 'ok ' if h_ok else 'BAD', msg))
        print('  overhangs: %s' % ('none' if not bad else '; '.join('z %.1f at %s %.1f mm2' % (o['z'], tuple(o['xy']), o['hang']) for o in bad)))
        print('  the hanging spots are the 4 head pockets:', all(min(abs(o['xy'][0]) - 60, 9) < 6 for o in bad) if bad else 'none hang')
        paths[k] = p
    return good, paths


def slice_box(paths):
    r = subprocess.run([sys.executable, os.path.join(config.REPO, 'tools', 'orca.py'), paths['pack_box_tall'], '--draft',
                        '--set', 'enable_support=1', '--set', 'support_on_build_plate_only=1',
                        '--set', 'brim_type=outer_only', *PS.GRIP, '--name', 'pack_box_tall', '--out', os.path.join(config.TWIN_OUT, 'grid', 'gcode')],
                       capture_output=True, text=True)
    print(r.stdout.strip()[-700:] or r.stderr[-800:])
    m = re.search(r'^\s+(.+?), ([\d.]+) g,', r.stdout, re.M)
    return dict(time=m.group(1).strip(), g=float(m.group(2))) if m else {}


def page(A, info):
    """the before and after, cut at mid-width; the 11-15 box as a ghost"""
    import base64
    from pack_through import mesh_of
    half = rect(-200, 200, 0, 200, -50, 200)
    old_rim = T.RIM - RAISE
    old = BX.outer(T.OX, T.OY, FLOOR, FLOOR + old_rim).cut(rect(-T.A_ / 2, T.A_ / 2, -T.B_ / 2, T.B_ / 2, FLOOR + T.BOT, FLOOR + old_rim + 1))
    st = [stacked(x, 7.5) for x in (-30.0, 30.0)]
    items = [('box', 'This box (cut)', 0xe0b35c, A['box'].intersect(half)), ('pack', 'Your pack, 47.4', 0x4a78b5, A['pack']),
             ('top', 'Your top', 0x5fb3a1, A['top'].intersect(half)), ('tpu', "Today's clips", 0xd9604a, A['under']),
             ('stack', 'Stacked M3 x 8 + nut', 0x55585e, T.PC.union([w for p in st for w in p])), ('old', 'The 11-15 box (ghost)', 0x9aa0a8, old.intersect(half))]
    P = []
    for k, n, c, w in items:
        V, F = mesh_of(w, 0.04)
        P.append(dict(k=k, name=n, color=c, v=base64.b64encode(V.tobytes()).decode(), f=base64.b64encode(F.tobytes()).decode()))
    meta = dict(info=info, top=T.TOP_Z0, ux=CLIP_X)
    html = open(os.path.join(HERE, 'pack_tall_view_template.html'), encoding='utf-8').read().replace('/*DATA*/', 'window.PARTS=' + json.dumps(P) + ';window.META=' + json.dumps(meta) + ';')
    p = os.path.join(config.TWIN_OUT, 'pack_tall_view.html')
    open(p, 'w', encoding='utf-8').write(html)
    print('wrote %s (%.1f MB)' % (p, len(html) / 1e6))


if __name__ == '__main__':
    A = T.build()
    good = check(A)
    g2, paths = export(A); good &= g2
    ip = os.path.join(config.TWIN_OUT, 'pack_tall_info.json')
    info = slice_box(paths) if 'slice' in sys.argv[1:] else (json.load(open(ip)) if os.path.exists(ip) else {})
    json.dump(info, open(ip, 'w'))
    page(A, info)
    print('checks:', 'all pass' if good else 'SOMETHING FAILED')
    sys.exit(0 if good else 1)
