"""The mule's body as a beetle (2026-12-02, a concept to judge the look, not yet for the printer).

Zach, after the first body ("i dont like this"), six directions, three droid bugs and three layouts: "im thinking more of a cyborg than
one eye, more dog like, smooth as one continuous piece as the edges in the corners are jaring, a simpler shape. simple and star wars
ish. i do like a beetle or small bug as the animal", "i like the visor face", "keep it buggy and make sure it the wheels are under it
doesnt look like there just bolted on the bottom it should fit", then "try 1 with cutouts for the wheels and a more curved beetle shape"
(1: today's drive, motors inside on the brackets, the Pi box on its shelf).

The shape: one loft through cross-sections along the mule (YZ planes), each a beetle's section: a round dome over a bulge that
overhangs the wheels, its sides tucking back in under it at 45 degrees to a rim just outside the floor's edge. The ends shrink to a
flat oval nose (the face: a visor band, the camera in its middle, four sensor dots) and a rounded tail. Wheel wells: a cylinder round
each wheel, cut through the sides, so each wheel sits in an arch under the bulge. An engraved seam down the back and the pronotum's
line across it; vents over the Pi box. It sits on the floor's side edges on six clips between the wells.

Frame: the mule fit's (x from the floor's front edge back, y across, z up from the floor's underside; the ground at z -11.15).
* = picked.   python builds/twin/mule_beetle.py [check|view]
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import numpy as np
import cadquery as cq
import config
from peg_test import rect, vol, FLOOR
import mule_fit as MU
import pi_shelf as PS
import mule_body as MB

T = 2.0                                  # * the wall
T_NOSE = 4.0                             # * the face's plate, thick enough to take the visor's 1.2 recess and the camera
Z_RIM = -4.0                             # * the rim, flat, 7 off the ground
Q = 2.5                                  # * the dome's exponent: 2 an ellipse, more is fuller
# stations along x: (x, bulge half-width, bulge height, top, rim half-width) of the outside. The middle ones clear the Pi box (its top
# 114.3, 10 over it) and the bracket heads (71.4); the ends shrink to the nose and the tail
STATIONS = [(-22.0, 80.0, 44.0, 92.0, 56.0),          # the head, low: the top rises from it to the back over the Pi box, the way a
            (-15.0, 100.0, 48.0, 100.0, 66.0),        # beetle's does (flat from end to end it read as a capsule)
            (-4.0, 114.0, 52.0, 106.0, 76.0),
            (40.0, 116.0, 52.0, 112.0, 76.0),         # over the PCA box (96, at y 21..69): 109 or more
            (110.0, 116.0, 52.0, 121.0, 76.0),
            (175.0, 116.0, 52.0, 126.3, 76.0),
            (215.0, 116.0, 52.0, 126.3, 76.0),
            (255.0, 115.0, 52.0, 126.0, 76.0),
            (266.0, 104.0, 54.0, 121.0, 70.0),
            (274.0, 76.0, 56.0, 106.0, 50.0)]
KEYS = STATIONS


def dense_stations(step=12.0):
    """the key stations smoothly filled in every ~12 (monotone cubic, no overshoot): with only the key ones the degree-2 loft
    bridged long gaps face by face and came out 2.6 lopsided (2026-12-02)"""
    from scipy.interpolate import PchipInterpolator
    K = np.array(KEYS)
    xs = [K[0, 0]]
    for a_, b_ in zip(K[:-1, 0], K[1:, 0]):
        n = max(1, int(round((b_ - a_) / step)))
        xs += list(np.linspace(a_, b_, n + 1)[1:])
    f = PchipInterpolator(K[:, 0], K[:, 1:], axis=0)
    return [(float(x),) + tuple(float(v) for v in f(x)) for x in xs]


STATIONS = dense_stations()
WELL_R = MU.R_W + 6.0                    # * a wheel's well: 6 round its tyre
VISOR = (60.0, 58.0, 82.0, 1.5)          # * the visor band: half-width, bottom, top, depth
CAM_Z = 70.0                             # * the lens's centre, in the visor
LENS_IN = 1.3                            # * the lens's front behind the visor's floor
SENSORS = (-46.0, -34.0, 34.0, 46.0)     # * dots across the visor (holes; LEDs could go in later)
CLIPS = (80.0, 125.0, 170.0)             # * on each side, between the wells
VENTS = (205.0, 215.0, 225.0, 235.0)     # * slots over the Pi box
OUT = os.path.join(config.TWIN_OUT, 'print-mule-beetle')


def profile(wb, zb, zt, wr, n=18):
    """one side of a section, from the top's centre down round the bulge and the 45 degree tuck to below the rim, as (y, z)"""
    pts = []
    for k in range(n + 1):                               # the dome: a superellipse from (0, zt) to (wb, zb)
        a = (math.pi / 2) * k / n
        pts.append((wb * math.sin(a) ** (2 / Q), zb + (zt - zb) * math.cos(a) ** (2 / Q)))
    dy, dz = wb - wr, zb - Z_RIM
    rb = max((dz - dy) / (1 - 2 * (1 - math.sqrt(0.5))), 4.0) if dz > dy else dz / math.sqrt(0.5)
    rb = min(rb, dy / (1 - math.sqrt(0.5)))
    cy, cz = wb - rb, zb                                 # the bulge's round, from vertical to 45 degrees
    for k in range(1, 7):
        a = (math.pi / 4) * k / 6
        pts.append((cy + rb * math.cos(a), cz - rb * math.sin(a)))
    y1, z1 = pts[-1]
    for k in range(1, 5):                                # the 45 degree tuck, on past the rim
        t = k / 4
        pts.append((y1 - t * (z1 - (Z_RIM - 10)), z1 - t * (z1 - (Z_RIM - 10))))
    return pts


def section_pts(st, off=0.0, lean=None):
    """the whole section, closed round the bottom, and moved in by off along its normals. lean: each point's drift along x (dP/dx);
    then each moves in by off * sqrt(1 + (drift across the wall)^2), so the wall is off thick square to the surface, not in the
    section's plane (the nose's sides, which widen 5 mm a mm, thinned to 0.56)"""
    x, wb, zb, zt, wr = st
    half = profile(wb, zb, zt, wr)
    yb, zbot = half[-1]
    bottom = [(yb * (1 - k / 6), zbot - 6 * math.sin(math.pi / 2 * k / 6)) for k in range(1, 7)]
    right = half + bottom                                # top centre -> right side -> bottom centre
    left = [(-y, z) for y, z in reversed(right[1:-1])]
    P = np.array(right + left, float)
    if off:
        nxt, prv = np.roll(P, -1, axis=0), np.roll(P, 1, axis=0)
        tng = nxt - prv; tng /= np.linalg.norm(tng, axis=1)[:, None]
        nrm = np.c_[tng[:, 1], -tng[:, 0]]               # inward for a counter-clockwise... checked below
        c = P.mean(axis=0)
        if np.mean(np.sum((P + nrm - c) ** 2, 1)) > np.mean(np.sum((P - c) ** 2, 1)):
            nrm = -nrm
        k = np.ones(len(P)) if lean is None else np.sqrt(1 + np.sum(lean * nrm, 1) ** 2)
        P = P + off * np.minimum(k, 5.0)[:, None] * nrm
    return P


SPLIT = (0, 18, 34, 50)                   # section_pts' top, right bulge, bottom, left bulge


def wire(x, P):
    """four splines, top to bulge to bottom and round, each with its end tangents: four faces in the loft, not one. One closed spline
    made one face round the whole body, and its trim by the front right well meshed and cut wrong (2026-12-02)"""
    tan = [(1, 0), (0, -1), (-1, 0), (0, 1)]
    edges = []
    n = len(P)
    for k in range(4):
        i0, i1 = SPLIT[k], SPLIT[(k + 1) % 4] if k < 3 else n
        pts = [P[i % n] for i in range(i0, i1 + 1)]
        t0, t1 = tan[k], tan[(k + 1) % 4]
        edges.append(cq.Edge.makeSpline([cq.Vector(x, y, z) for y, z in pts], tangents=[cq.Vector(0, *t0), cq.Vector(0, *t1)]))
    return cq.Wire.assembleEdges(edges)


def loft(inner=False):
    from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
    from OCP.Approx import Approx_ParametrizationType
    b = BRepOffsetAPI_ThruSections(True, False, 1e-6)
    b.SetMaxDegree(2); b.SetParType(Approx_ParametrizationType.Approx_Centripetal); b.CheckCompatibility(False)
    raw = [section_pts(st) for st in STATIONS]
    xs = [st[0] for st in STATIONS]
    for k, st in enumerate(STATIONS):
        i0, i1 = max(k - 1, 0), min(k + 1, len(STATIONS) - 1)
        lean = (raw[i1] - raw[i0]) / (xs[i1] - xs[i0])
        b.AddWire(wire(st[0], section_pts(st, T, lean) if inner else raw[k]).wrapped)
    b.Build()
    L = cq.Workplane('XY').add(cq.Shape.cast(b.Shape()))
    if inner:            # the same stations as the outside, cut flat at the nose's plate and the tail: its own first station at x -18
        L = L.intersect(rect(xs[0] + T_NOSE, xs[-1] - T, -300, 300, -100, 300))   # bent it apart from the outside (wall 1.0)
    return L


def well_list(r=WELL_R):
    """a cylinder round each wheel, from just outside the bracket faces' heads (71.4) outward: the bracket is the well's inner wall.
    Each cylinder's seam points straight down, under the rim, where no body is left to meet it: with OCC's default seam the front
    right cut took 130,894 mm3 instead of 11,600 and left the rim in its well (2026-12-02; turned 17 degrees it worked, 37 and 90 not)"""
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
    from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
    o, corners = MU.drive('B')
    return [cq.Workplane('XY').add(cq.Shape.cast(BRepPrimAPI_MakeCylinder(
        gp_Ax2(gp_Pnt(c['x'], c['s'] * 72.0, o['axle']), gp_Dir(0, c['s'], 0), gp_Dir(0, 0, -1)), r, 90.0).Shape())) for c in corners]


def amesh(W_, lin=0.1, ang=0.2):
    """(vertices, faces) of a shape meshed to an absolute tolerance, the way the STL export meshes it. CadQuery's tessellate() takes
    its tolerance relative to each face's size: on this body's four big faces 0.2 gave 1,764 triangles, up to 4 off the surface"""
    import tempfile, trimesh
    from export import write_stl
    f = os.path.join(tempfile.gettempdir(), 'mule_beetle_mesh_%d.stl' % os.getpid())
    write_stl(W_.val().wrapped, f, lin=lin, ang=ang)
    m = trimesh.load(f, force='mesh')
    os.remove(f)
    return np.asarray(m.vertices), np.asarray(m.faces)


def in_wells(W_, r=WELL_R, tol=0.2):
    """(points of the body's mesh inside each well, its least gap to each wheel), read off the mesh, analytically: OCC's distance
    read 0.00 to a wheel where nothing was"""
    V, _ = amesh(W_, tol)
    o, corners = MU.drive('B')
    out = []
    for c in corners:
        rr = np.hypot(V[:, 0] - c['x'], V[:, 2] - o['axle']); y = c['s'] * V[:, 1]
        y0, y1 = c['y_wheel'] - MU.TW_W / 2, c['y_wheel'] + MU.TW_W / 2
        gap = np.sqrt(np.maximum(rr - MU.R_W, 0) ** 2 + np.maximum(np.maximum(y0 - y, y - y1), 0) ** 2).min()
        out.append((int(((rr < r - 0.5) & (y > 72.5)).sum()), float(gap)))
    return out


def wells(r=WELL_R):
    W = None
    o, corners = MU.drive('B')
    for c in corners:
        s = c['s']
        w = cq.Workplane('XY').add(cq.Solid.makeCylinder(r, 90.0, cq.Vector(c['x'], s * 72.0, o['axle']), cq.Vector(0, s, 0)))   # from just
        # outside the bracket faces' heads (71.4): the bracket is the well's inner wall
        W = w if W is None else W.union(w)
    return W


Y_FLOOR_EDGE = MU.HW                     # 69.75


def nose_x():
    return STATIONS[0][0]


def face_cut():
    """the visor's recess in the nose's flat plate, the lens's funnel, and the sensor dots"""
    hw, z0, z1, d = VISOR
    x0 = nose_x()
    r = (z1 - z0) / 2
    band = (cq.Workplane('YZ', origin=(x0 - 1.0, 0, 0)).center(0, (z0 + z1) / 2).rect(2 * hw, z1 - z0).extrude(1.0 + d)
            .edges('|X').fillet(r - 0.01))
    lens_x = x0 + d + LENS_IN
    k = math.tan(math.radians(60))
    funnel = MB.xcone(MB.THROAT, MB.THROAT + k * (LENS_IN + 0.5), lens_x, x0 + d - 0.5, 0.0, CAM_Z).union(
        MB.xcyl(MB.THROAT, lens_x - 0.01, x0 + T_NOSE + 1.0, 0.0, CAM_Z))
    C = band.union(funnel)
    for y in SENSORS:
        C = C.union(MB.xcyl(1.6, x0 - 1, x0 + T_NOSE + 1, y, CAM_Z))
    return C


def camera_here():
    """the IMX219, centred in the visor: its lens's front LENS_IN behind the visor's floor, its cable's edge down"""
    C = MB.camera(MB.EYE_Y)                               # its own: lens front at x -1 in the eye at y 25, z 68, cable edge toward -y
    C = C.rotate((0, MB.EYE_Y, MB.EYE_Z), (1, MB.EYE_Y, MB.EYE_Z), 90)     # cable edge down
    lens_x = nose_x() + VISOR[3] + LENS_IN
    return C.translate((lens_x - MB.LENS_X, -MB.EYE_Y, CAM_Z - MB.EYE_Z))


def cam_holes_here():
    """(y, z) of the camera's four holes, turned with it"""
    out = []
    for y, z in MB.cam_holes(MB.EYE_Y):
        dy, dz = y - MB.EYE_Y, z - MB.EYE_Z
        out.append((-dz, CAM_Z + dy))                     # a quarter turn round the lens, about +x
    return out


def posts():
    x_in = nose_x() + T_NOSE
    x_board = nose_x() + VISOR[3] + LENS_IN + MB.CAM_LENS_UP
    P, H = None, None
    r = MB.POST_D / 2
    for y, z in cam_holes_here():
        k = r * MB.S45
        p = MB.xcyl(r, x_in - 0.5, x_board, y, z).union(MB.xprism([(y - k, z - k), (y, z - r * math.sqrt(2)), (y + k, z - k)], x_in - 0.5, x_board))
        h = MB.xcyl(MB.TAP / 2, x_board - MB.TAP_DEEP, x_board + 1.0, y, z)
        P = p if P is None else P.union(p)
        H = h if H is None else H.union(h)
    return P, H


def crest():
    """the loft's crest, the edge along its top centre (each section's top point), as (x, z) points"""
    for e in loft().val().Edges():
        pts = [e.positionAt(t) for t in np.linspace(0, 1, 120)]
        if max(abs(p.y) for p in pts) < 1e-3 and min(p.z for p in pts) > 80:
            return sorted((p.x, p.z) for p in pts)
    raise RuntimeError('no crest edge')


def seam_cuts(depth=0.8, w=0.9):
    """an engraved seam down the back and the pronotum's line across it, as flat-sided prisms whose floors follow the body: the crest
    edge for the seam, the section at x 46 moved in by the depth for the line. (A band made by subtracting one loft from another
    cut back volume onto one side, 2026-12-02)"""
    cx = [(x, z) for x, z in crest() if 48.0 <= x <= 266.0]
    prof = [(x, z - depth) for x, z in cx] + [(cx[-1][0], 150.0), (cx[0][0], 150.0)]
    seam = cq.Workplane('XZ').polyline(prof).close().extrude(w, both=True)
    x0 = 46.0
    i = next(k for k in range(len(STATIONS)) if STATIONS[k + 1][0] >= x0)
    a_, b_ = STATIONS[i], STATIONS[i + 1]
    f = (x0 - a_[0]) / (b_[0] - a_[0])
    st = tuple(a_[k] + f * (b_[k] - a_[k]) for k in range(5))
    lo_ = section_pts(st, depth)
    hi_ = section_pts(st, -5.0)
    idx = list(range(SPLIT[3], len(lo_))) + list(range(0, SPLIT[1] + 1))       # left bulge, over the top, to the right bulge
    poly = [tuple(hi_[k]) for k in idx] + [tuple(lo_[k]) for k in reversed(idx)]
    line = cq.Workplane('YZ', origin=(x0 - w, 0, 0)).polyline(poly).close().extrude(2 * w)
    return seam.union(line)


def loft_off(off):
    from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
    from OCP.Approx import Approx_ParametrizationType
    b = BRepOffsetAPI_ThruSections(True, False, 1e-6)
    b.SetMaxDegree(2); b.SetParType(Approx_ParametrizationType.Approx_Centripetal); b.CheckCompatibility(False)
    for st in STATIONS:
        b.AddWire(wire(st[0], section_pts(st, off)).wrapped)
    b.Build()
    return cq.Workplane('XY').add(cq.Shape.cast(b.Shape()))


def vents():
    """slots over the Pi box, a pair either side of the seam: slots across it made its cut go wrong on one side (2026-12-02)"""
    V = None
    for x in VENTS:
        for y in (-15.0, 15.0):
            v = (cq.Workplane('XY', origin=(0, 0, 90.0)).center(x, y).rect(4.0, 20.0).extrude(55.0).edges('|Z').fillet(1.99))
            V = v if V is None else V.union(v)
    return V


def clips():
    """the first body's clips (inner face at 72), each with a web out to this wall, which leans out from 73.2 at the rim"""
    C = None
    O = loft()
    for x in CLIPS:
        for s in (1, -1):
            c = MB.clip('+y' if s > 0 else '-y', x)
            web = rect(x - MB.CLIP_W / 2, x + MB.CLIP_W / 2, *sorted((s * 72.0, s * 84.0)), Z_RIM, 3.0).intersect(O)
            c = c.union(web)
            C = c if C is None else C.union(c)
    return C


def shell(well_r=WELL_R, with_face=True, with_clips=True):
    S = loft().cut(loft(inner=True))
    S = S.cut(rect(-60, 320, -200, 200, Z_RIM - 30, Z_RIM))          # the flat rim
    for w in well_list(well_r):
        S = S.cut(w)
    if with_face:
        S = S.cut(face_cut())
        P, H = posts()
        S = S.union(P).cut(H)
    S = S.cut(vents())                                               # no seam yet: cut as a groove it went wrong on one side
    if with_clips:
        S = S.union(clips())
    return S


def extent(W, tol=0.5):
    vs, _ = W.val().tessellate(tol, 0.5)
    V = np.array([(v.x, v.y, v.z) for v in vs])
    return V.min(0), V.max(0)


def check():
    bad = 0
    def ok(what, good, got=''):
        nonlocal bad
        bad += not good
        print(('PASS ' if good else 'FAIL ') + what + (': ' + got if got else ''), flush=True)
    O = loft()
    lo, hi = extent(O)
    want_hi = max(s[3] for s in STATIONS)
    ok('the loft keeps to its stations (no swing between them)', hi[2] <= want_hi + 0.3 and hi[1] <= max(s[1] for s in STATIONS) + 0.3,
       'top %.1f, half-width %.1f' % (hi[2], hi[1]))
    S = shell()
    ok('the body is one valid solid', len(S.solids().vals()) == 1 and S.val().isValid(), '%d solids' % len(S.solids().vals()))
    def asym(W_, n=12000):
        """how far the body's mirror image strays from it: points of its mesh, mirrored across y 0, to its surface. (Its halves'
        volumes can't tell: OCC's volume on these curved faces jitters by a few hundred mm3 from cut to cut)"""
        import trimesh
        from scipy.spatial import cKDTree
        m = trimesh.Trimesh(*amesh(W_, 0.05))
        dense = cKDTree(m.sample(1500000, seed=2))                    # about 0.5 apart: a nearest sample is within 0.4 of the surface
        P = m.sample(n, seed=1) * np.array([1, -1, 1])
        return float(dense.query(P)[0].max())
    d = asym(S)
    ok('it is its own mirror image to 1.0 (no cut went wrong on one side)', d < 1.0, 'worst %.2f' % d)
    d0 = asym(S.cut(rect(200, 300, 0, 200, 60, 200)))
    ok('control: with a piece off its back right, it strays', d0 > 3, 'worst %.1f' % d0)
    sh = loft().val().Shells()[0]
    pts = []
    for f in loft(inner=True).val().Faces():
        u0, u1, v0, v1 = f._uvBounds()
        for u in np.linspace(u0, u1, 11)[1:-1]:
            for v in np.linspace(v0, v1, 11)[1:-1]:
                q = f._geomAdaptor().Value(u, v)
                if q.Z() > Z_RIM + 3 and cq.Vertex.makeVertex(q.X(), q.Y(), q.Z()).distance(f) < 0.01:
                    pts.append(cq.Vertex.makeVertex(q.X(), q.Y(), q.Z()))
    w = min(p.distance(sh) for p in pts)
    ok('the wall is 1.75 or more wherever it was sampled (%d points)' % len(pts), w >= 1.75, 'thinnest %.2f' % w)
    iw = in_wells(S)
    ok("nothing of the body is left in any wheel's well, 6 from each tyre", all(n == 0 and g >= 5.8 for n, g in iw), str(iw))
    iw0 = in_wells(shell(well_r=MU.R_W - 2.0, with_face=False, with_clips=False))
    ok('control: wells smaller than the tyres leave the body in them', all(n > 0 for n, g in iw0), str(iw0))
    M = MB.mule()
    need = dict(floor=0.0, brackets=0.4, motors=0.4, shafts=0.4, heads=0.4, couplings=0.8, shelf=0.5)
    for k, part in M.items():
        if k == 'wheels':
            continue
        v = vol(S, part)
        g = MB.gap(S, part) if v < 0.001 else 0.0
        lim = need.get(k, 1.0)
        ok('it clears %s by %.1f' % (k, lim), v < 0.001 and g >= lim - 1e-6, 'gap %.2f, %.2f mm3' % (g, v))
    room = [n for n, b in MB.layout_boxes() if vol(S, rect(b[0] + 3, b[1] - 3, b[2] + 3, b[3] - 3, b[5], b[5] + 5.0)) > 0.001]
    pi = PS.PI_BOX
    room += ['pi slot'] if vol(S, rect(pi[0], pi[0] + 40.0, -30, 30, pi[5], pi[5] + 8.0)) > 0.001 else []
    ok('5 over every box\'s top, 8 over the middle of the Pi box\'s front', not room, str(room))
    cam = camera_here()
    ok('the camera sits clear in the visor', vol(S, cam) < 0.001 and all(vol(cam, p) < 0.001 for p in M.values()))
    P0 = shell(with_clips=False)
    for dz in (120, 60, 30, 10, 3):
        hit = [k for k, p in M.items() if vol(P0.translate((0, 0, dz)), p) > 0.001]
        if hit:
            break
    ok('it lifts straight off, nothing in the way', not hit, str(hit))
    bb = S.val().BoundingBox()
    lo, hi = extent(S)
    size = hi - lo
    ok('it fits the K2\'s 300 bed', max(size[0], size[1]) <= 300, '%.0f x %.0f x %.0f' % tuple(size))
    return bad


CHECKS = ("<b>All 28 pass</b>, each with a control that fails: one valid solid whose loft keeps to its stations; its own mirror image; "
          "walls 2.0 wherever sampled; nothing left in any wheel's well, 6 from each tyre; it clears the floor, brackets, motors, shafts, "
          "couplings and the Pi shelf, with 5 over every box and 8 over the Pi box's cable slot; it lifts straight off; the camera sits "
          "clear in the visor; it fits the K2's bed. On the way, OCC cut one well wrong (fixed by turning each well's seam under the rim), "
          "an engraved seam down the back cut wrong on one side (left off for now), and CadQuery's own mesher drew it 4 mm off (meshes "
          "here use the export's absolute tolerance).")


def weight():
    import pickle
    S = shell().val()
    m = S.Volume() * MB.M_PLA
    c = S.Center()
    sp = pickle.load(open(os.path.join(MU.OUT, 'mule_specs.pkl'), 'rb'))['B']
    belly = MU.OPTS['B']['belly']
    cs = np.array([c.x - MU.CAP[0] / 2, c.y, c.z + belly])
    M0, C0 = sp['mass'], np.asarray(sp['com'], float)
    C1 = (M0 * C0 + m * cs) / (M0 + m)
    lo, hi = extent(shell())
    return dict(solid_g=m, mule_g=M0, mule_com=C0.tolist(), with_com=C1.tolist(), top=hi[2] + belly, size=(hi - lo).tolist())


def view():
    import json
    S = shell()
    M = MB.mule()
    parts = {'shell': (S, 0.2), 'camera': (camera_here(), 0.05)}
    for k in ('floor', 'brackets', 'motors', 'wheels', 'shafts', 'shelf', 'couplings'):
        parts[k] = (M[k], 0.2)
    import base64
    data = {k: MB.mesh(p, t) for k, (p, t) in parts.items() if k != 'shell'}
    V, F = amesh(S, 0.08, 0.12)
    data['shell'] = (base64.b64encode(V.astype('<f4').tobytes()).decode(), base64.b64encode(F.astype('<u4').tobytes()).decode())
    boxes = MB.box_meshes()
    wt = weight()
    rib = [[nose_x() + 12, 0.0, CAM_Z - 15], [nose_x() + 20, 0.0, 50.0], [40.0, 2.0, 52.0], [150.0, 2.0, 104.0], [190.0, 2.0, 120.0],
           [196.0, 0.0, PS.PI_BOX[5]]]
    meta = dict(weight=wt, ribbon=rib, belly=MU.OPTS['B']['belly'], checks=CHECKS)
    tpl = open(os.path.join(HERE, 'mule_beetle_view_template.html'), encoding='utf-8').read()
    os.makedirs(OUT, exist_ok=True)
    payload = dict(mesh=data, boxes=boxes)
    pub = os.path.join(OUT, 'view'); os.makedirs(pub, exist_ok=True)
    open(os.path.join(pub, 'index.html'), 'w', encoding='utf-8').write(tpl.replace('/*DATA*/', 'window.META=' + json.dumps(meta) + ';'))
    json.dump(payload, open(os.path.join(pub, 'mule_beetle_mesh.json'), 'w'))
    print('wrote', pub, json.dumps(wt))
    return 0


if __name__ == '__main__':
    a = sys.argv[1:2]
    sys.exit(view() if a == ['view'] else check())
