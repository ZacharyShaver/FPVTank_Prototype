"""The walled bay: the spring stack's test rig with walls and a screwed lid, in place of the hoop (2026-11-11).

Zach's bench on the spring stack: it survived about 5 drops, but kicked hard "it will slide to the left or right across the belt
thing and this could maybe lead to it falling out ... the boxes well end up benefiting from sitting on a wall". The hoop had no end
stops, and only the clip's friction held along it. His pick for the next print: "Walled bay".

    python builds/twin/walled_bay.py           # builds, checks with controls, STLs in builds/twin/out/print/, builds/twin/out/walled_bay_view.html
    python builds/twin/walled_bay.py slice     # the same, and slices the two pieces (draft, not sent)

The rig:
  floor    his floor patch reprinted with four corner posts grown on it, so nothing between floor and walls can come apart
  walls    an L-shaped post at each corner of the PCA box, WALL_GAP off its faces: the stack meets a wall, in x and in y, after its
           pegs' own play. The middle of every side stays open for the ESC's and the PCA's wires
  lid      a flat plate on the posts' tops, at the hoop's top bar height, so it squeezes the top clip the same 0.75. Four M3 screws
           into the posts hold it down against the clip

Reused as printed: both ESC boxes and tops, the PCA box, his PCA top and case, the TPU clips. Frame: spring_stack.py's (z up from the
patch's underside). * = picked, for Zach to OK or measure.
"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import cadquery as cq
import config
from export import write_stl, health
import peg_test as PT
from peg_test import rect, cyl, vol
import part_boxes as BX
from part_boxes import shift
import spring_stack as SS

PRINT = BX.PRINT
WALL_GAP = 0.4        # * post face to the PCA box. Over the pegs' 0.25 of room, so the pegs locate and the posts only meet a crash
POST_T = 5.8          # * post thickness: the patch's edge (x 46.0) less the box's face and the gap. 1.65 of wall round the pilot
POST_LEG = 12.0       # * how far each leg runs along the box from its corner. The rest of each side is open for wires
LID_T = 3.0           # * the lid plate
PILOT = 2.5           # * an M3 tapping hole in PLA
SCREW_L = 12.0        # M3 x 12: through the lid, 9.0 into a post. Zach, 2026-11-11: "I have M3x12's use that"
PILOT_DEEP = 11.0     # the pilot's depth: the screw's 9.0 into the post, and 2.0 more
CLEAR = 3.4           # the lid's screw holes
TOP_Z = SS.LID_Z      # the posts' tops: the hoop's top bar, so the clip is squeezed the same 0.75


def pca_box_extent():
    b = SS.build()['pca_box'].val().BoundingBox()
    return b.xmin, b.xmax, b.ymin, b.ymax


X0, X1, Y0, Y1 = pca_box_extent()                     # -39.8..39.8, -32.3..2.3
IX0, IX1, IY0, IY1 = X0 - WALL_GAP, X1 + WALL_GAP, Y0 - WALL_GAP, Y1 + WALL_GAP


def pilot_xy():
    """each post's pilot, in its corner block, centred in the post's thickness both ways"""
    return [(sx * ((IX1 if sx > 0 else -IX0) + POST_T / 2), (IY1 + POST_T / 2) if sy > 0 else (IY0 - POST_T / 2)) for sx in (-1, 1) for sy in (-1, 1)]


def posts():
    F = None
    for sx in (-1, 1):
        for sy in (-1, 1):
            xi = IX1 if sx > 0 else IX0                   # the inner face across x
            yi = IY1 if sy > 0 else IY0
            xo, yo = xi + sx * POST_T, yi + sy * POST_T
            leg_x = rect(*sorted((xi - sx * POST_LEG, xo)), *sorted((yi, yo)), 0.0, TOP_Z)      # runs along x, outside the y face
            leg_y = rect(*sorted((xi, xo)), *sorted((yi - sy * POST_LEG, yo)), 0.0, TOP_Z)      # runs along y, outside the x face
            P = leg_x.union(leg_y)
            F = P if F is None else F.union(P)
    for x, y in pilot_xy():
        F = F.cut(cyl(PILOT, TOP_Z - PILOT_DEEP, TOP_Z + 1.0, x, y))
    return F


def floor():
    """his patch, with the posts grown on it as one piece"""
    return PT.patch().union(posts())


def lid():
    x0, x1 = IX0 - POST_T, IX1 + POST_T
    y0, y1 = IY0 - POST_T, IY1 + POST_T
    F = rect(x0, x1, y0, y1, TOP_Z, TOP_Z + LID_T)
    for x, y in pilot_xy():
        F = F.cut(cyl(CLEAR, TOP_Z - 1.0, TOP_Z + LID_T + 1.0, x, y))
    return F


def screws():
    S = None
    for x, y in pilot_xy():
        s = cyl(2.9, TOP_Z + LID_T - SCREW_L, TOP_Z + LID_T, x, y).union(cyl(5.7, TOP_Z + LID_T, TOP_Z + LID_T + 1.65, x, y))
        S = s if S is None else S.union(s)
    return S


def build():
    A = SS.build()
    A.pop('hoop')
    A.pop('patch')
    A['floor'] = floor()
    A['lid'] = lid()
    A['screws'] = screws()
    return A


STACK = ('esc_box', 'esc', 'esc_top', 'clip_esc', 'pca_box', 'case', 'pca_top')


def check(A):
    ok = True

    def line(what, good, got=''):
        nonlocal ok
        ok &= bool(good)
        print('  %-80s %s %s' % (what, got, 'ok' if good else 'FAIL'))
    F, L = A['floor'], A['lid']
    print('--- the posts and the stack')
    for k in STACK + ('clip_top',):
        v = vol(posts(), A[k]); line('the posts clear the %s' % k, v < 1e-3, '%.3f mm3' % v)
    v = vol(posts(), shift(A['pca_box'], x=WALL_GAP + 0.1)); line('control: the PCA box %.1f along x meets a post' % (WALL_GAP + 0.1), v > 1e-3, '%.3f mm3' % v)
    v = vol(posts(), shift(A['pca_box'], x=WALL_GAP - 0.1)); line('and %.1f along x is still clear' % (WALL_GAP - 0.1), v < 1e-3, '%.3f mm3' % v)
    v = vol(posts(), shift(A['pca_box'], y=WALL_GAP + 0.1)); line('control: %.1f along y meets a post' % (WALL_GAP + 0.1), v > 1e-3, '%.3f mm3' % v)
    line('the pegs locate before a post touches: their room %.2f under the gap %.2f' % ((BX.HOLE - SS.LOC) / 2, WALL_GAP), (BX.HOLE - SS.LOC) / 2 < WALL_GAP)
    print('--- how it gets in: each piece lowered from above, in order')
    for k in STACK + ('clip_top',):
        hit = max(vol(posts(), shift(A[k], z=dz)) for dz in (5.0, 20.0, 45.0, 90.0))
        line('the %s comes down between the posts' % k, hit < 1e-3, '%.3f mm3' % hit)
    wide = rect(X0 - 1.0, X1 + 1.0, Y0, Y1, 50.0, 60.0)
    v = vol(posts(), wide); line('control: a box 1 mm wider each end hits the posts', v > 1, '%.2f mm3' % v)
    print('--- the wires\' ways out')
    for name, r in (('the ESC\'s lead window (+y, x -18..18)', rect(-18.0, 18.0, Y1, Y1 + 8.0, 10.0, TOP_Z)),
                    ('the PCA\'s ends (x, y -18..-12)', rect(X1, X1 + 8.0, -18.0, -12.0, 42.0, 77.0)),
                    ('the PCA\'s far end', rect(X0 - 8.0, X0, -18.0, -12.0, 42.0, 77.0))):
        v = vol(posts(), r); line('open: %s' % name, v < 1e-3, '%.3f mm3' % v)
    v = vol(posts(), rect(X1, X1 + 8.0, Y0 - 2.0, Y0 + 2.0, 42.0, 77.0)); line('control: a corner is closed', v > 1, '%.2f mm3' % v)
    print('--- the lid')
    v = vol(L, A['clip_top']); line('it squeezes the top clip', v > 0.5, '%.2f mm3' % v)
    sq = A['clip_top'].val().BoundingBox().zmax - TOP_Z; line('by the same squeeze as the hoop, %.2f' % SS.SQUEEZE, abs(sq - SS.SQUEEZE) < 0.02, '%.2f mm' % sq)
    v = vol(shift(L, z=SS.SQUEEZE + 0.01), A['clip_top']); line('control: raised by the squeeze, it only touches', v < 1e-3, '%.3f mm3' % v)
    for k in STACK:
        v = vol(L, A[k]); line('it clears the %s' % k, v < 1e-3, '%.3f mm3' % v)
    v = vol(L, F); line('it sits on the posts, not in them', v < 1e-3, '%.3f mm3' % v)
    v = vol(shift(L, z=-0.2), F); line('control: 0.2 lower is in the posts', v > 1, '%.2f mm3' % v)
    print('--- the screws')
    v = vol(A['screws'], L); line('each goes through the lid\'s hole', v < 1e-3, '%.3f mm3' % v)
    v = vol(A['screws'], shift(L, x=1.5)); line('control: the lid 1.5 off, the holes miss', v > 1, '%.2f mm3' % v)
    v = vol(A['screws'], F); line('each threads into its post (M3 x %.0f into a %.1f pilot)' % (SCREW_L, PILOT), v > 1, '%.1f mm3' % v)
    bite = SCREW_L - LID_T; line('thread in the post %.1f, the pilot %.1f deep' % (bite, PILOT_DEEP), 6.0 <= bite < PILOT_DEEP)
    wall = POST_T / 2 - PILOT / 2; line('wall round each pilot %.2f (his eye passed about 1.4)' % wall, wall >= 1.4)
    for k in STACK + ('clip_top',):
        v = vol(A['screws'], A[k]); line('the screws clear the %s' % k, v < 1e-3, '%.3f mm3' % v)
    b = F.val().BoundingBox(); p = PT.patch().val().BoundingBox()
    line('the floor keeps the patch\'s footprint (%.0f x %.0f)' % (p.xlen, p.ylen), abs(b.xlen - p.xlen) < 0.01 and abs(b.ylen - p.ylen) < 0.01, '%.1f x %.1f' % (b.xlen, b.ylen))
    return ok


def export():
    good, paths = True, {}
    lp = lid()
    items = dict(floor=floor(), lid=lp.rotate((0, 0, 0), (1, 0, 0), 180))
    for k, w in items.items():
        bb = w.val().BoundingBox()
        w = w.translate((0, 0, -bb.zmin))
        p = os.path.join(PRINT, 'bay_%s.stl' % k)
        write_stl(w.val().wrapped, p, lin=0.02, ang=0.2)
        h_ok, msg = health(p); good &= bool(h_ok)
        b = w.val().BoundingBox()
        print('  %-6s %5.1f x %5.1f x %5.1f  %s %s' % (k, b.xlen, b.ylen, b.zlen, 'ok ' if h_ok else 'BAD', msg))
        paths[k] = p
    return good, paths


def slice_plate(paths):
    r = subprocess.run([sys.executable, os.path.join(config.REPO, 'tools', 'orca.py'), paths['floor'], paths['lid'], '--draft', '--set', 'brim_type=outer_only',
                        '--set', 'brim_width=5', '--set', 'enable_support=0', '--name', 'walled_bay', '--out', os.path.join(config.TWIN_OUT, 'grid', 'gcode')],
                       capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr[-800:])
    m = re.search(r'^\s+(.+?), ([\d.]+) g,', r.stdout, re.M)
    return dict(time=m.group(1).strip(), g=float(m.group(2))) if m else dict(time='', g=0.0)


def page(A, info):
    BOX, TOP, PART, CASEC, CLIP, WALL = 0xe0b35c, 0x5fb3a1, 0x4a78b5, 0xd9c39e, 0xd9604a, 0x8f8fd6
    P = dict(floor=BX.enc_w(A['floor'], (0, 0), 'Floor with posts', 'all', 'floor', 1, 0xb9c4d0, 'Your floor patch, reprinted with an L-shaped post grown at each corner of the PCA box, %.1f off its faces. The middle of every side is open for wires. To print.' % WALL_GAP, tol=0.1))
    P['esc_box'] = BX.enc_w(A['esc_box'], (0, 0), 'ESC box', 'all', 'box', 2, BOX, 'The one you printed, as it is.')
    P['esc'] = BX.enc_w(A['esc'], (0, 0), 'Your ESC', 'all', 'part', 2, PART, 'Your caliper: 45 x 24 x 34.')
    P['esc_top'] = BX.enc_w(A['esc_top'], (0, 0), 'ESC top', 'all', 'top', 3, TOP, 'The one you printed.')
    P['clip_esc'] = BX.enc_w(A['clip_esc'], (0, 0), 'Clip on the ESC', 'all', 'clip', 3, CLIP, 'A TPU clip you printed, blades down.', tol=0.02)
    P['pca_box'] = BX.enc_w(A['pca_box'], (0, 0), 'PCA box', 'all', 'box', 4, BOX, 'The one you printed. It comes down between the posts with %.1f a side: the pegs locate it, and the posts only meet it in a crash.' % WALL_GAP)
    Bo, Lo = BX.case_tris()
    P['case_base'] = BX.enc_t(Bo, SS.AT, 'Your PCA case, base', 'all', 'part', 5, CASEC, 'Not changed.', z=SS.H_ESC)
    P['case_lid'] = BX.enc_t(Lo, SS.AT, 'Your PCA case, lid', 'all', 'part', 5, 0xc9b48c, 'Not changed.', z=SS.H_ESC)
    P['pca_top'] = BX.enc_w(A['pca_top'], (0, 0), 'PCA top', 'all', 'top', 6, TOP, 'The one you printed.')
    P['clip_top'] = BX.enc_w(A['clip_top'], (0, 0), 'Clip under the lid', 'all', 'clip', 6, CLIP, 'A TPU clip, blades up. The lid squeezes it %.2f, as the hoop did.' % SS.SQUEEZE, tol=0.02)
    P['lid'] = BX.enc_w(A['lid'], (0, 0), 'Lid', 'all', 'lid', 7, WALL, 'A flat %.0f mm plate on the four posts, where the robot\'s lid would be. To print.' % LID_T, tol=0.1)
    P['screws'] = BX.enc_w(A['screws'], (0, 0), 'Four M3 x %.0f' % SCREW_L, 'all', 'part', 7, 0x7a838c, 'Button heads through the lid, %.0f mm into each post\'s %.1f pilot. Bare plastic.' % (SCREW_L - LID_T, PILOT), tol=0.05)
    steps = ['Your floor patch, now with four corner posts. They stand %.1f off the PCA box, so the stack can only move as far as its pegs let it, then it meets a wall.' % WALL_GAP,
             'The ESC box drops onto the floor between the posts, and the ESC clicks in, as before.', 'The ESC top goes on, with a clip under it.',
             'The PCA box comes down between the posts onto the ESC top.', 'Your case snaps in.', 'The PCA top goes on, and a clip plugs into it, blades up.',
             'The lid goes on the posts and squeezes the clip %.2f. Four M3 screws hold it down.' % SS.SQUEEZE]
    answers = [('How does it get in?', 'Everything comes down from above, between the posts, in the same order as before. The lid goes on last, then four screws.'),
               ('What holds it?', 'Down: the lid, through the clip, and the lid is screwed to the posts. Sideways, both ways: the posts, after %.2f of peg play and %.2f more of gap.' % ((BX.HOLE - SS.LOC) / 2, WALL_GAP - (BX.HOLE - SS.LOC) / 2)),
               ('Why does it go this way?', 'Your kick slid the stack along the hoop, which had nothing at its ends. In the robot the floor is fixed and there are walls. This is that, on the bench.'),
               ('What happens upside down?', 'The stack hangs on the clip, the lid is screwed down, and nothing can slide out of the sides.'),
               ('What about the wires?', 'Only the corners are walled. The middle of every side is open: the ESC\'s lead window and the PCA\'s ends are clear.')]
    guesses = [('Wall gap', '%.1f' % WALL_GAP, 'Post to PCA box. Over the pegs\' %.2f, so the pegs still locate. Tighter could pinch on print error.' % ((BX.HOLE - SS.LOC) / 2)),
               ('Screws', 'M3 x %.0f' % SCREW_L, 'Yours ("I have M3x12\'s use that"). %.0f mm into the post. Measured: no.' % (SCREW_L - LID_T)),
               ('Pilot', '%.1f' % PILOT, 'An M3 tapping hole in PLA, bare plastic. Untested here.'),
               ('Post', '%.1f thick, legs %.0f' % (POST_T, POST_LEG), '%.2f of wall round each pilot. Grown on a %.1f mm floor: whether the floor bends under a kick is part of the test.' % (POST_T / 2 - PILOT / 2, PT.FLOOR)),
               ('Lid height', '%.1f' % TOP_Z, 'The hoop\'s top bar, so the clip is squeezed the same %.2f.' % SS.SQUEEZE)]
    prints = [dict(name='Floor with posts', mat='PLA', **info), dict(name='Lid (same plate)', mat='PLA', time='', g=0.0)]
    tests = ['Build it, lid on, screws in. Does every piece come down between the posts by hand?',
             'Drop it a few times, then kick it as hard as before. Does the stack move, and how far?',
             'Do the screws hold in bare plastic, and does the floor bend where the posts meet it?']
    meta = dict(steps=steps, answers=[dict(q=q, a=a) for q, a in answers], guesses=[dict(name=n, value=v, why=w) for n, v, w in guesses], prints=prints, tests=tests,
                noise=SS.noise(), center=[SS.AT[0], SS.AT[1], 42.0], r=78.0,
                n=dict(loc=SS.LOC, back=SS.BACK, hole=BX.HOLE, room=(BX.HOLE - SS.LOC) / 2, squeeze=SS.SQUEEZE, rise=SS.CLIP_RISE, peg=BX.PEG_LONG, lid=SS.ROOM, pad=BX.GAP, press=SS.PN.PRESS))
    html = open(SS.TEMPLATE, encoding='utf-8').read().replace('/*DATA*/', 'window.PARTS=' + json.dumps(P) + ';window.META=' + json.dumps(meta) + ';')
    html = html.replace('<title>Spring Stack</title>', '<title>Walled Bay</title>').replace(' Not sent to the printer.', '')
    p = os.path.join(config.TWIN_OUT, 'walled_bay_view.html')
    open(p, 'w', encoding='utf-8').write(html)
    print('wrote %s (%.1f MB)' % (p, len(html) / 1e6))


if __name__ == '__main__':
    A = build()
    print('Walled bay: wall gap %.1f, posts %.1f thick, lid at %.1f' % (WALL_GAP, POST_T, TOP_Z))
    good = check(A)
    g2, paths = export(); good &= g2
    info = slice_plate(paths) if 'slice' in sys.argv[1:] else dict(time='', g=0.0)
    page(A, info)
    print('checks:', 'all pass' if good else 'SOMETHING FAILED')
    sys.exit(0 if good else 1)
