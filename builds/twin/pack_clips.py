"""NOT PRINTED 2026-11-20: superseded by pack_tall.py. Zach chose a taller box that keeps today's clips and leaves room under the top
for a stacked part's nut ("the tpu standoffs we have today gives enough room for them i think").

Thin TPU clips for the through-peg pack box (2026-11-15, evening). Supersedes the spring stack's clip under that box's top.

Zach's bench: the old clips are "far too tall and cause the top to bend". His caliper (process/measure-sheets/2026-11-15-clip-gap.html):
A, the box rim down to the pack's top, 1.3 (drawn 3.0: the pack stands about 1.7 over his model's 45.7); B, an old clip free, 3.0; C, its solid
body, 2.1. A 2.1 body can't fit a 1.3 gap, so the body jammed and bent the top; the blades never worked. His call: "Thinner clips".

The new clip keeps the old one's prongs (they "lock into the top very well") and footprint; its solid body drops to 0.8, under the 1.3 gap with
0.5 to spare, and its two 0.8 blades lean at 45 degrees as before, about 4 N a clip at the squeeze, near the old drawn clip; it was the jammed body, not 4 N, that bent the top. Three free heights on one strip, so one TPU
swap picks the squeeze: 1.8, 2.0 and 2.2 free press the pack 0.5, 0.7 and 0.9. Told apart by their ends: square, one end cut, both ends cut.

    python builds/twin/pack_clips.py           # builds, checks with controls, STL strip in builds/twin/out/print/, the page
    python builds/twin/pack_clips.py slice     # the same, and slices the strip in TPU

Frame: the clip's own: y along it (across the box), z up from its seat on the top's underside, blades up. * = picked, for Zach to OK or measure.
"""
import base64, json, math, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import cadquery as cq
import config
from export import write_stl, health
from peg_test import rect, vol, FLOOR
import part_boxes as BX
import spring_stack as SS
import pack_stack as PS
import pack_through as T

GAP = 1.3                        # his caliper A: rim (the top's underside) down to the pack's top, mid-length
OLD_BODY, OLD_FREE = 2.1, 3.0    # his caliper C and B of a printed old clip (B may read low: the jaws press TPU blades)
BODY = 0.8                       # * the solid body, the stop: two lines when it lies on its side. 0.5 under the gap
BLADE = 0.8                      # * blade thickness, two lines (the strip's thinnest, 11-11)
LEAN = 45.0                      # * degrees from the body's face, as the old clip: about 4 N a clip, so two hold a ~300 g pack (3 N) off the stop upside down; 30 gave 1.3 N
FREES = (1.8, 2.0, 2.2)          # * free heights on the strip: squeeze 0.5, 0.7, 0.9
EACH = 3                         # of each: the box takes two
WEB = 0.8                        # half the gap between the blade roots, as the old clip
CUT = 1.0                        # the end cuts that tell the heights apart
CLIP_L, CLIP_D = SS.CLIP_L, SS.CLIP_D
E_TPU = SS.E_TPU                 # * 40 MPa, a guess for printed 95A
STRIP = os.path.join(SS.PRINT, 'pack_clips_strip_TPU.stl')
SLICE = os.path.join(config.TWIN_OUT, 'pack_clips_slice.json')
TEMPLATE = os.path.join(HERE, 'pack_clips_view_template.html')


def parts(free, cuts=0):
    """(body with prongs, blades) of one clip, seat at z 0, prongs down, blades up"""
    h = CLIP_L / 2
    B = rect(-CLIP_D / 2, CLIP_D / 2, -h, h, 0.0, BODY)
    for s in (-1, 1):
        B = B.union(rect(-CLIP_D / 2, CLIP_D / 2, *sorted((s * (7.5 - SS.PRONG / 2), s * (7.5 + SS.PRONG / 2))), -BX.PEG_LONG, 0.3))
    for s in (-1, 1)[:cuts]:
        B = B.cut(SS.outline([(s * (h + 1), BODY + 1), (s * (h - CUT), BODY + 1), (s * (h - CUT), BODY), (s * (h + 1), BODY - CUT - 1)][::s]))
    w, run = BLADE / math.sin(math.radians(LEAN)), (free - BODY) / math.tan(math.radians(LEAN))
    L = None
    for s in (-1, 1):
        z0 = BODY - 0.2
        r0 = 0.2 / math.tan(math.radians(LEAN))
        pts = [(s * (WEB - r0), z0), (s * (WEB - r0 + w), z0), (s * (WEB + w + run), free), (s * (WEB + run), free)]
        b = SS.outline(pts if s > 0 else pts[::-1])
        L = b if L is None else L.union(b)
    return B, L


def clip(free, cuts=0):
    B, L = parts(free, cuts)
    return B.union(L)


def force(free):
    """N at the drawn squeeze: two blades as cantilevers leaning at LEAN, pressed square to the body. Rough: E is a guess, the root isn't clamped"""
    L = (free - BODY) / math.sin(math.radians(LEAN)) + BLADE
    k_perp = 3 * E_TPU * (CLIP_D * BLADE ** 3 / 12) / L ** 3
    k = k_perp / math.cos(math.radians(LEAN)) ** 2
    return 2 * k * (free - GAP)


def at_top(c, x):
    """flipped under the pack box's top, on its grid holes, as PS.clip_at"""
    return SS.shift(c.rotate((0, 0, 0), (0, 1, 0), 180), x, 0.0, T.TOP_Z0)


def real_pack():
    """the pack at his caliper: its top GAP under the rim"""
    return rect(-T.PACK[0] / 2, T.PACK[0] / 2, -T.PACK[1] / 2, T.PACK[1] / 2, FLOOR + T.BOT, T.TOP_Z0 - GAP)


def old_body():
    """the old clip's solid part as printed (his C), a box over its footprint: the control"""
    return rect(-SS.CLIP_D / 2, SS.CLIP_D / 2, -SS.CLIP_L / 2, SS.CLIP_L / 2, 0.0, OLD_BODY)


def check():
    ok = True

    def line(name, good, note=''):
        nonlocal ok
        ok &= bool(good)
        print('  %-62s %s %s' % (name, 'pass' if good else 'FAIL', note))

    P = real_pack()
    print('the clips under the top, the pack at his caliper (gap %.1f)' % GAP)
    for f in FREES:
        B, L = parts(f)
        vb = sum(vol(at_top(B, x), P) for x in PS.UNDER_X)
        vl = sum(vol(at_top(L, x), P) for x in PS.UNDER_X)
        line('free %.1f: the body clears the pack' % f, vb < 1e-6, '(%.2f mm3; clear by %.2f)' % (vb, GAP - BODY))
        line('free %.1f: the blades press it, %.1f' % (f, f - GAP), vl > 1e-3 and f - GAP < f - BODY, '(%.2f mm3; travel %.1f before the stop)' % (vl, f - BODY))
    vo = sum(vol(at_top(old_body(), x), P) for x in PS.UNDER_X)
    line('control: the old clip as printed jams its body into the pack', vo > 1.0, '(%.0f mm3, %.1f deep: the bow)' % (vo, OLD_BODY - GAP))
    vt = sum(vol(at_top(parts(FREES[0])[0], x), rect(-T.PACK[0] / 2, T.PACK[0] / 2, -T.PACK[1] / 2, T.PACK[1] / 2, FLOOR + T.BOT, T.TOP_Z0 - BODY + 0.3)) for x in PS.UNDER_X)
    line('control: a pack 0.8 taller still meets the body', vt > 1e-3, '(%.1f mm3)' % vt)
    noise = abs(SS.CLIP_BODY - OLD_BODY)
    line('the body\'s margin is over 3x the old body\'s print error', GAP - BODY > 3 * noise, '(%.2f against %.2f: drawn 2.25, printed 2.1)' % (GAP - BODY, noise))
    print('the hold')
    for f in FREES:
        print('    free %.1f: about %.1f N a clip at %.1f squeeze (old blades, drawn: %.1f N at 0.75; jammed: no limit)' % (f, force(f), f - GAP, SS.clip_force(SS.BLADE, SS.SQUEEZE)))
    for f in FREES:
        c = clip(f)
        line('free %.1f: one solid' % f, len(c.solids().vals()) == 1)
    return ok


def lay():
    """the strip: EACH of each height in a row, lying on their sides (the nozzle draws the outline), thin to tall along x"""
    out = None
    for row in range(EACH):
        x = 0.0
        for i, f in enumerate(FREES):
            c = clip(f, i).rotate((0, 0, 0), (0, 1, 0), 90)
            b = c.val().BoundingBox()
            c = c.translate((x - b.xmin, row * (b.ylen + 4.0) - b.ymin, -b.zmin))
            out = c if out is None else out.add(c)
            x += b.xlen + 4.0
    return out


def export():
    os.makedirs(os.path.dirname(STRIP), exist_ok=True)
    S = cq.Compound.makeCompound(lay().vals())
    write_stl(S.wrapped, STRIP, lin=0.01, ang=0.2)
    h_ok, msg = health(STRIP)
    b = S.BoundingBox()
    print('  strip %5.1f x %5.1f x %5.1f  %s (%d bodies, as meant)' % (b.xlen, b.ylen, b.zlen, msg, EACH * len(FREES)))
    return STRIP


def slice_strip():
    r = subprocess.run([sys.executable, os.path.join(config.REPO, 'tools', 'orca.py'), STRIP, '--material', 'TPU', '--set', 'wall_loops=4',
                        '--set', 'enable_support=0', '--set', 'brim_type=no_brim', '--name', 'pack_clips', '--out', os.path.join(config.TWIN_OUT, 'grid', 'gcode')],
                       capture_output=True, text=True)
    print(r.stdout[-600:], r.stderr[-300:])
    m = re.search(r'^\s+(.+?), ([\d.]+) g,', r.stdout, re.M)
    res = dict(time=m.group(1).strip(), g=float(m.group(2))) if m else {}
    json.dump(res, open(SLICE, 'w'))
    return res


def page(info):
    from pack_through import mesh_of
    pk = real_pack()
    top = T.top()
    box = T.box(T.SCREWS)
    old = [at_top(SS.clip(SS.BLADE), x) for x in PS.UNDER_X]
    items = [('box', 'Pack box (cut at mid-width)', 0xe0b35c, box), ('pack', 'Your pack, at your caliper', 0x4a78b5, pk),
             ('top', 'Pack top', 0x5fb3a1, top), ('old', 'Old clips (as drawn)', 0x9aa0a8, T.PC.union(old))]
    for f, col in zip(FREES, (0xd9604a, 0xc2410c, 0x8f2d0a)):
        items.append(('c%.1f' % f, 'New clips, %.1f free' % f, col, T.PC.union([at_top(clip(f, FREES.index(f)), x) for x in PS.UNDER_X])))
    half = rect(-200, 200, 0, 200, -50, 200)
    P = []
    for k, n, c, w in items:
        if k in ('box', 'top'):
            w = w.intersect(half)
        V, F = mesh_of(w, 0.03)
        P.append(dict(k=k, name=n, color=c, v=base64.b64encode(V.tobytes()).decode(), f=base64.b64encode(F.tobytes()).decode()))
    meta = dict(info=info, gap=GAP, body=BODY, frees=FREES, force=[round(force(f), 1) for f in FREES], ux=list(PS.UNDER_X), top=T.TOP_Z0)
    html = open(TEMPLATE, encoding='utf-8').read().replace('/*DATA*/', 'window.PARTS=' + json.dumps(P) + ';window.META=' + json.dumps(meta) + ';')
    p = os.path.join(config.TWIN_OUT, 'pack_clips_view.html')
    open(p, 'w', encoding='utf-8').write(html)
    print('wrote %s (%.1f MB)' % (p, len(html) / 1e6))


if __name__ == '__main__':
    good = check()
    export()
    info = slice_strip() if 'slice' in sys.argv[1:] else (json.load(open(SLICE)) if os.path.exists(SLICE) else {})
    if os.path.exists(TEMPLATE):
        page(info)
    print('checks:', 'all pass' if good else 'SOMETHING FAILED')
    sys.exit(0 if good else 1)
