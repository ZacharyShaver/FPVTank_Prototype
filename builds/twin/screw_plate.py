"""The screw plate: labelled M2 and M3 holes in steps, so Zach can find which hole each screw really wants (2026-11-11).

Zach, after the walled bay: "The biggest issue is the screw holes ... these holes most of the time dont fit the screw type that you
plan ... print me a screw plate with portions for m2 and m3 screws with small variations in size that are labled". Every part so far
drew M3 at a 2.5 tapping hole and a 3.4 clearance hole (pan_coil_b, tree_parts, walled_bay), untested on this printer.

    python builds/twin/screw_plate.py          # builds, checks, builds/twin/out/print/screw_plate.stl, builds/twin/out/screw_plate_view.html
    python builds/twin/screw_plate.py slice    # the same, and slices it (not sent)

Four rows, each a step of its own thickness, holes straight through so any screw length works:
  M3 tap    the screw cuts its own thread into the plastic        10 mm thick (an M3 x 12 pokes out 2)
  M2 tap                                                           6 mm thick
  M3 pass   the screw slides through and the head bears on it     3 mm, a lid's thickness
  M2 pass                                                          3 mm
Each hole's drawn diameter is engraved below it. All vertical (drilled along z), as every screw hole drawn so far. Sliced with his
normal profile: no X-Y hole compensation, so what fits here is what to draw.
"""
import base64, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import numpy as np
import cadquery as cq
import config
from export import write_stl, health
from peg_test import rect, cyl, vol, mesh_of

PRINT = os.path.join(config.TWIN_OUT, 'print')
PITCH = 10.0          # * hole to hole
ROW = 16.0            # * each row's depth (y): the hole 6 from its back edge, the label below
HOLE_IN = 6.0         # the hole's centre from the row's back edge: >= 4 of wall to the step at the biggest hole
LABEL_IN = 12.4       # the label's centre from the back edge
NAME_W = 15.0         # the strip at the left for the row's name
TEXT, ENGRAVE = 3.2, 0.5
ROWS = [  # name, thickness, diameters. Centred on the sizes drawn so far (2.5 and 3.4 for M3)
    ('M3 tap', 10.0, (2.3, 2.5, 2.7, 2.9, 3.1)),
    ('M2 tap', 6.0, (1.5, 1.7, 1.9, 2.1, 2.3)),
    ('M3 pass', 3.0, (3.1, 3.3, 3.5, 3.7, 3.9)),
    ('M2 pass', 3.0, (2.1, 2.3, 2.5, 2.7, 2.9))]
W = NAME_W + PITCH * 5 + 2.0


def row_y(i):
    """row i's back edge (rows run toward -y)"""
    return -i * ROW


def holes():
    for i, (name, t, ds) in enumerate(ROWS):
        for j, d in enumerate(ds):
            yield i, name, t, d, NAME_W + PITCH * (j + 0.5), row_y(i) - HOLE_IN


def text(s, x, y, z, size=TEXT):
    return cq.Workplane('XY').workplane(offset=z - ENGRAVE).center(x, y).text(s, size, ENGRAVE + 1.0, combine=False, kind='bold')


def plate():
    P = None
    for i, (name, t, ds) in enumerate(ROWS):
        s = rect(0, W, row_y(i) - ROW, row_y(i), 0, t)
        P = s if P is None else P.union(s)
    for i, name, t, d, x, y in holes():
        P = P.cut(cyl(d, -1.0, t + 1.0, x, y))                       # through, overrunning both faces
        P = P.cut(text('%.1f' % d, x, row_y(i) - LABEL_IN, t))
    for i, (name, t, ds) in enumerate(ROWS):                         # the row's name, two lines, in the left strip
        a, b = name.split()
        P = P.cut(text(a, NAME_W / 2, row_y(i) - 5.5, t, 3.6))
        P = P.cut(text(b, NAME_W / 2, row_y(i) - 11.0, t, 3.6))
    return P


def check(P):
    ok = True

    def line(what, good, got=''):
        nonlocal ok
        ok &= bool(good)
        print('  %-62s %s %s' % (what, got, 'ok' if good else 'WRONG'))
    print('Each hole is open all the way through, at its drawn size:')
    for i, name, t, d, x, y in holes():
        v = vol(P, cyl(d - 0.02, -0.5, t + 0.5, x, y))
        line('%s %.1f, through %.0f mm' % (name, d, t), v < 1e-3, '%.3f mm3' % v)
    print('Controls, which must read above zero:')
    i, name, t, d, x, y = next(holes())
    v = vol(P, cyl(d + 0.2, 0.5, t - 0.5, x, y)); line('a pin 0.2 over %s %.1f hits plastic' % (name, d), v > 0.1, '%.2f mm3' % v)
    v = vol(rect(0, W, -ROW, 0, 0, 10.0), cyl(d - 0.02, -0.5, 10.5, x, y)); line('the same hole in an undrilled block', v > 1, '%.1f mm3' % v)
    print('Walls:')
    dmax = max(max(ds) for _, _, ds in ROWS)
    line('hole to hole, biggest hole (%.1f)' % dmax, PITCH - dmax >= 4.0, '%.1f mm' % (PITCH - dmax))
    for i, (name, t, ds) in enumerate(ROWS):
        e = min(HOLE_IN, ROW - HOLE_IN) - max(ds) / 2
        line('%s: hole edge to the row edge' % name, e >= 3.0, '%.2f mm' % e)
    line('labels sit below their holes, not on them', LABEL_IN - HOLE_IN - dmax / 2 - TEXT / 2 >= 1.0, '%.2f mm gap' % (LABEL_IN - HOLE_IN - dmax / 2 - TEXT / 2))
    bb = P.val().BoundingBox()
    print('Plate %.1f x %.1f, %.0f to %.0f mm thick' % (bb.xlen, bb.ylen, min(r[1] for r in ROWS), bb.zlen))
    return ok


def export(P):
    p = os.path.join(PRINT, 'screw_plate.stl')
    write_stl(P.val().wrapped, p, lin=0.01, ang=0.1)               # fine facets: a coarse mesh would shrink the holes
    h_ok, msg = health(p)
    print('  screw_plate.stl  %s %s' % ('ok ' if h_ok else 'BAD', msg))
    return bool(h_ok), p


def slice_it(path):
    r = subprocess.run([sys.executable, os.path.join(config.REPO, 'tools', 'orca.py'), path, '--name', 'screw_plate',
                        '--set', 'enable_support=0', '--out', os.path.join(config.TWIN_OUT, 'grid', 'gcode')], capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr[-800:])
    m = re.search(r'^\s+(.+?), ([\d.]+) g,', r.stdout, re.M)
    return dict(time=m.group(1).strip(), g=float(m.group(2))) if m else dict(time='', g=0.0)


def page(P, info):
    V, F = mesh_of(P, 0.01)
    data = dict(v=base64.b64encode(V.tobytes()).decode(), f=base64.b64encode(F.tobytes()).decode(),
                rows=[dict(name=n, t=t, ds=list(ds)) for n, t, ds in ROWS], info=info, w=W, h=ROW * len(ROWS))
    html = open(os.path.join(HERE, 'screw_plate_view_template.html'), encoding='utf-8').read().replace('/*DATA*/', 'window.PLATE=' + json.dumps(data) + ';')
    p = os.path.join(config.TWIN_OUT, 'screw_plate_view.html')
    open(p, 'w', encoding='utf-8').write(html)
    print('wrote %s (%.1f MB)' % (p, len(html) / 1e6))


if __name__ == '__main__':
    P = plate()
    good = check(P)
    g2, path = export(P); good &= g2
    info = slice_it(path) if 'slice' in sys.argv[1:] else dict(time='', g=0.0)
    page(P, info)
    print('checks:', 'all pass' if good else 'SOMETHING FAILED')
    sys.exit(0 if good else 1)
