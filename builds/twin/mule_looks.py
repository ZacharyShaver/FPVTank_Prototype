"""Three new looks for the mule's cover (2026-12-08), concepts to pick from, not for the printer yet.

Zach: "make a cool designs for the mule. search photos online of robot designs and star wars robots to see if you can pull up a few
options that may fit. keep it relatively simple". Each look borrows a shape language, not a character:
  floor droid   the small floor droids' low black stepped box, greeble panels, a light bar   (black, grey, red)
  dome turret   an astromech's round-topped head and single round eye, over the Pi            (white, grey, red, black)
  rover         a planetary rover's flat deck, solar-cell grid and camera mast; a UGV's stripe  (grey, black, red, white)
and the beetle as drawn (mule_cover.py), in red, for comparison. Only his filaments: black, white, grey, red (12-05).

Every look is the beetle's method (three outlines intersected, the wall an inset) with the beetle's bottom kept: the same plan, the
slab sides at 78 down to the rim, the chin round the back wheel's path and the nose round the 100 mm wheel. So the rim test, the step
clearances and "inside the wheels" carry over; only the top changes. Picked numbers are marked *. Not drawn yet for any look: screw
bosses, the camera's posts, vents, plate screws. Frame: the mule fit's.   python builds/twin/mule_looks.py [view]
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import cadquery as cq
import config
from peg_test import rect, vol
import mule_cover as C
import mule_body as MB
import pi_shelf as PS

T, YS, ZR = C.T, C.Y_SIDE, C.Z_RIM
LOW = [(C.CHIN_X, -30.0)] + C._chin()[::-1] + [(-20.0, 40.0)]           # the beetle's back, up to its chamfer's foot
NOSE = [(274.0, 42.0)] + C._nose() + [(C._nose()[-1][0], -30.0)]       # and its front, down from the front wall
HEADER = (244.5, 249.6, -15.7, 35.1)                                    # the Pi's Dupont plugs, x and y (12-08's measure)
TALL = PS.PI_BOX[5] + 10.0                                              # his tallest thing, the top of his "5-10mm" over them
G_PER_CM3, MIN_PER_G = 1.24, (11 * 60 + 34) / 343.0                    # PLA; the beetle shell's slice, 11 h 34 m for 343 g (rough)

LOOKS = {
    'floor droid': dict(
        profile=LOW + [(-20.0, 92.0), (-8.0, 104.0), (176.0, 104.0), (176.0, 127.0), (264.0, 127.0), (274.0, 108.0)] + NOSE,   # *
        section=[(60.0, 127.0), (74.0, 110.0), (YS, 80.0), (YS, ZR)]),                                                     # *
    'dome turret': dict(
        profile=LOW + [(-20.0, 94.0), (-8.0, 106.0), (262.0, 106.0), (274.0, 94.0)] + NOSE,                                # *
        section=[(70.0, 106.0), (YS, 98.0), (YS, ZR)]),                                                                    # *
    'rover': dict(
        profile=LOW + [(-20.0, 115.0), (-8.0, 127.0), (262.0, 127.0), (274.0, 115.0)] + NOSE,                              # *
        section=[(66.0, 127.0), (YS, 115.0), (YS, ZR)]),                                                                   # *
}
TURRET = (178.0, 270.0, 62.0, 142.0, 12.0, 18.0)     # * x from, to, half-width, top, corner radius (20 came 3.6 off the Pi box's
                                                     #   corners), top edge radius
EYE = (120.0, 14.0, 9.0)                             # * the camera's eye in the turret's face: height, ring radii
MAST = (236.0, -40.0, 18.0, 168.0)                   # * the rover's mast: x, y, square, its top (hollow 14 for the 22-pin ribbon)
HEAD = (24.0, 30.0, 18.0)                            # * its camera head: along, across, tall


def prisms(section, profile, d=0.0):
    S, Pf, Pl = C.ccw(C.section_poly(section)), C.ccw(profile), C.ccw(C.PLAN)
    if d:
        S, Pf, Pl = C.inset(S, d), C.inset(Pf, d), C.inset(Pl, d)
    a = cq.Workplane('YZ', origin=(-100, 0, 0)).polyline(S).close().extrude(500)
    b = cq.Workplane('XZ').polyline(Pf).close().extrude(300, both=True)
    c = cq.Workplane('XY', origin=(0, 0, -100)).polyline(Pl).close().extrude(400)
    return a.intersect(b).intersect(c)


def turret(d=0.0, down=90.0):
    x0, x1, hw, top, r, rt = TURRET
    W = cq.Workplane('XY', origin=((x0 + x1) / 2, 0, down)).rect(x1 - x0 - 2 * d, 2 * (hw - d)).extrude(top - d - down)
    return W.edges('|Z').fillet(r - d).faces('>Z').edges().fillet(rt - d)


def finish(S):
    """the beetle's bottom: the flat rim, the chin's trim, the coupling slots"""
    return S.cut(rect(-100, 400, -200, 200, -100, ZR)).cut(C.back_trim()).cut(C.coupling_slots())


def shell(name, deck_drop=0.0):
    L = LOOKS[name]
    pf = [(x, z - deck_drop if z > 100 else z) for x, z in L['profile']]
    O, I = prisms(L['section'], pf), prisms(L['section'], pf, T)
    if name == 'dome turret':
        O, I = O.union(turret()), I.union(turret(T, 80.0))
    return finish(O.cut(I))


def ring(x, y, z, r0, r1, t, axis=(1, 0, 0)):
    a = cq.Solid.makeCylinder(r0, t, cq.Vector(x, y, z), cq.Vector(*axis))
    b = cq.Solid.makeCylinder(r1, t + 2, cq.Vector(x - axis[0], y - axis[1], z - axis[2]), cq.Vector(*axis))
    return cq.Workplane('XY').add(a).cut(cq.Workplane('XY').add(b))


def disc(x, y, z, r, t, axis=(1, 0, 0)):
    return cq.Workplane('XY').add(cq.Solid.makeCylinder(r, t, cq.Vector(x, y, z), cq.Vector(*axis)))


def side_panels(xs, z0, z1, w, proud=1.5):
    W = None
    for x in xs:
        for s in (1, -1):
            p = rect(x - w / 2, x + w / 2, *sorted((s * (YS - 0.2), s * (YS + proud))), z0, z1)
            W = p if W is None else W.union(p)
    return W


def details(name):
    """the look's other pieces, {part: (Workplane, colour)}: plates and trim, each its own print or a filament swap"""
    if name == 'floor droid':
        grid = None
        for x in (20, 48, 76, 104, 132, 160):
            for y in (-36, -12, 12, 36):
                p = rect(x - 11, x + 11, y - 9, y + 9, 104 - 0.2, 105.5)
                grid = p if grid is None else grid.union(p)
        grille = rect(190, 250, -40, 40, 127 - 0.2, 129.0)
        for x in range(196, 246, 8):
            grille = grille.cut(rect(x, x + 4, -34, 34, 128.0, 130))
        return {'side panels': (side_panels(range(18, 170, 30), 64.0, 88.0, 22.0), 'grey'),
                'deck plates': (grid, 'grey'), 'grille': (grille, 'grey'),
                'light bar': (rect(274 - 0.2, 275.5, -40, 40, 100.0, 104.0), 'red'),
                'lens': (disc(274 - 0.2, 0, C.CAM_Z, 9.0, 1.2), 'black')}
    if name == 'dome turret':
        x1 = TURRET[1]
        band = turret(-1.0, 108.0).intersect(rect(0, 400, -200, 200, 108.0, 114.0)).cut(turret(0.2, 100.0))
        return {'eye ring': (ring(x1 - 0.2, 0, EYE[0], EYE[1], EYE[2], 2.5), 'red'),
                'lens': (disc(x1 - 0.2, 0, EYE[0], EYE[2], 1.2), 'black'),
                'band': (band, 'grey'),
                'side panels': (side_panels((40, 110), 40.0, 80.0, 56.0), 'grey'),
                'lamp': (disc(x1 - 0.2, 34.0, 128.0, 5.0, 2.0), 'red')}
    if name == 'rover':
        x, y, sq, top = MAST
        frame = rect(4, 170, -56, 56, 127 - 0.2, 129.0)
        cells = None
        for cx in range(10, 168, 20):
            for cy in (-41, -14, 13, 40):
                c = rect(cx, cx + 18, cy - 12, cy + 12, 129.0 - 0.2, 129.8)
                cells = c if cells is None else cells.union(c)
        hl, hw, hh = HEAD
        mast = rect(x - sq / 2, x + sq / 2, y - sq / 2, y + sq / 2, 127 - 0.2, top)
        head = rect(x - hl / 2, x + hl / 2, y - hw / 2, y + hw / 2, top, top + hh)
        return {'solar frame': (frame, 'grey'), 'cells': (cells, 'black'), 'mast': (mast, 'grey'), 'head': (head, 'white'),
                'lens': (disc(x + hl / 2 - 0.2, y, top + hh / 2, 6.0, 1.2), 'black'),
                'stripe': (side_panels((125,), 60.0, 68.0, 270.0, 1.0), 'red')}
    return {}


COLOURS = {'floor droid': 'black', 'dome turret': 'white', 'rover': 'grey', 'beetle': 'red'}
HEX = dict(black='#1f2326', white='#eef0ee', grey='#8e959b', red='#c8312b')


def check():
    bad = 0
    def ok(what, good, got=''):
        nonlocal bad
        bad += 0 if good else 1
        print('  %-4s %-82s %s' % ('ok' if good else 'FAIL', what, got))
    M = MB.mule()
    need = dict(floor=0.0, brackets=0.4, motors=0.4, shafts=0.4, heads=0.4, couplings=0.8, shelf=0.5)
    boxes = MB.layout_boxes()
    pi = PS.PI_BOX
    def room(S):
        r = [n for n, b in boxes if vol(S, rect(b[0] + 3, b[1] - 3, b[2] + 3, b[3] - 3, b[5], b[5] + 5.0)) > 0.001]
        return r + (['tallest'] if vol(S, rect(*HEADER, pi[5], TALL)) > 0.001 else [])
    band = rect(-60, 310, 81.25, 140, -11.15, 300).union(rect(-60, 310, -140, -81.25, -11.15, 300))
    out = {}
    for name in LOOKS:
        print(name)
        S = shell(name); D = details(name)
        ok('one valid solid', len(S.solids().vals()) == 1 and S.val().isValid(), '%d solids' % len(S.solids().vals()))
        hit = [k for k, p in M.items() if k != 'wheels' and (vol(S, p) > 0.001 or MB.gap(S, p) < need.get(k, 1.0) - 1e-6)]
        ok('clears the motors, brackets, couplings, floor and shelf by the beetle\'s margins', not hit, str(hit))
        r = room(S)
        ok("5 over every box's top, and over the Pi's plugs to his tallest thing (+10)", not r, str(r))
        g = MB.gap(S, rect(*pi))
        ok('the Pi box has 5 or more all round', g >= 5.0, 'gap %.2f' % g)
        v = vol(S, band) + sum(vol(W, band) for W, _ in D.values())
        ok('nothing past 1 inside the wheels\' inner faces', v < 0.001, '%.2f mm3' % v)
        dh = [k for k, (W, _) in D.items() if any(vol(W, p) > 0.001 for p in M.values())]
        ok('its plates and trim touch nothing on the mule', not dh, str(dh))
        lo, hi = MB.extent(S, 0.5)
        ok("the shell fits the K2's bed (296, and under 290 tall)", max(hi[0] - lo[0], hi[1] - lo[1]) <= 296 and hi[2] - lo[2] <= 290,
           '%.0f x %.0f x %.0f' % tuple(hi - lo))
        grams = (S.val().Volume() + sum(W.val().Volume() for W, _ in D.values())) / 1000 * G_PER_CM3
        out[name] = dict(grams=grams, hours=grams * MIN_PER_G / 60, top=float(hi[2]))
        print('       about %.0f g, %.1f h (rough, the beetle\'s rate), top at z %.0f' % (grams, grams * MIN_PER_G / 60, hi[2]))
    r0 = room(shell('floor droid', deck_drop=8.0))
    ok('control: the floor droid with its decks 8 lower reads short of room', bool(r0), str(r0))
    v0 = vol(side_panels((100,), 60.0, 70.0, 20.0, proud=4.0), band)
    ok('control: a side panel 4 proud reaches past the wheels\' faces', v0 > 0.001, '%.1f mm3' % v0)
    print('%d failed' % bad)
    return bad, out


def view():
    import json
    bad, stats = check()
    pub = os.path.join(config.TWIN_OUT, 'mule_looks'); os.makedirs(pub, exist_ok=True)
    import mule_floor_thick as FT
    M = MB.mule()
    rest = dict(floor=MB.mesh(FT.floor(), 0.15))
    for k in ('brackets', 'motors', 'wheels', 'shafts', 'couplings', 'shelf'):
        rest[k] = MB.mesh(M[k], 0.25)
    looks = {}
    for name in LOOKS:
        looks[name] = [(COLOURS[name], MB.mesh(shell(name), 0.15))] + [(c, MB.mesh(W, 0.1)) for W, c in details(name).values()]
    plates = [C.head(), C.pronotum(), C.seam(), C.tail(), C.tag_plate()]
    looks['beetle'] = [('red', MB.mesh(C.shell(), 0.15))] + [('black', MB.mesh(p, 0.1)) for p in plates] + [('white', MB.mesh(C.tag_white(), 0.1))]
    stats['beetle'] = dict(grams=343 + 35 + 21, hours=12.75, top=C.Z_TOP + C.PLATE_T)
    meta = dict(stats=stats, failed=bad, hex=HEX)
    tpl = open(os.path.join(HERE, 'mule_looks_view_template.html'), encoding='utf-8').read()
    open(os.path.join(pub, 'index.html'), 'w', encoding='utf-8').write(tpl.replace('/*DATA*/', 'window.META=' + json.dumps(meta) + ';'))
    json.dump(dict(rest=rest, looks=looks, boxes=MB.box_meshes()), open(os.path.join(pub, 'mule_looks_mesh.json'), 'w'))
    print('wrote', pub, '%.1f MB' % (os.path.getsize(os.path.join(pub, 'mule_looks_mesh.json')) / 1e6))
    return bad


if __name__ == '__main__':
    sys.exit(view() if sys.argv[1:2] == ['view'] else check()[0])
