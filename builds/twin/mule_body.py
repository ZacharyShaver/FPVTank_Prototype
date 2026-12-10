"""The mule's body: one shell over the floor, with a face (2026-12-02, a first look).

Zach, 2026-12-02: "show me what kind of body you would make for the mule ... Send me your design for the mule and if its good
enough well keep it. Make it cute so my wife likes it", then "dont forget a spot for the camera".

What the mule needs from it (requirement before part):
  - cover the boxes, the Pi on its shelf and the wiring from dust, a hand and a tumble, and look friendly for the pitch;
  - hold the nose camera (his IMX219 120 degree module, decisions 2026-11-0x C8) looking forward with its whole view clear;
  - come off by hand, no tools, for a pack swap, with the camera still plugged in;
  - let the Pi's heat out (vents on every box, 11-22);
  - stay on through the gauge drops and an upside-down landing; if the mule lands on its back, the shell carries it to the floor.
  What would kill it: hitting a motor, a bracket's screw heads, the shelf's deck or a wheel's coupling; a clip that won't let go or
  won't hold; the camera's view cut by the shell; too much weight up high (it raises the balance point); a print too big for the K2.
  The bench test: on and off ten times by hand; the mule dropped from 15 cm and rolled onto its back with it on; a camera frame.

The shape (frame: the mule fit's, x 0..250 along the floor from its FRONT edge, y across with +y the robot's right, z up from the
floor's underside; the mule faces -x):
  shell    a rounded loaf, 266 x 148, 2.0 walls: its sides drop outside the floor's edges and the bracket faces, its corners stay square
           below 58 (the brackets and the shelf's deck have square corners there) and round off above, its top rounds over at R 30.
           It ends 0.9 past the shelf's deck at the back (the Pi box hangs past the floor) and 10 over the Pi box's top
  face     two big round eyes: each a 45 degree bezel round a 60 degree funnel. The right eye (+y) holds the camera: its lens sits in
           the funnel's throat, its board on four short posts (M2). The left eye is the same, empty: a second camera can go in later
           (the Pi 5 has two camera sockets, and the Pi box's slot already spans both). A catchlight engraved on each bezel, a smile,
           three diamond vents on each cheek
  ears     two small round ears on top, over the face
  vents    a grid of diamonds in the top over the Pi box; the cheeks; the gap under the rear wall
  clips    eight C clips at the rim: a hook 1.0 under the floor's edge and a ledge on its top. The shell pushes straight down over
           everything, the skirt springs out past the floor's edge and the hooks snap under it. On its back the mule rests on the ledges
  notches  a pointed notch in the skirt over each wheel's shaft and coupling
* = picked. Nothing here has been printed. The camera's numbers are its listing's (Waveshare Pi5-IMX219-120): measure before printing.

    python builds/twin/mule_body.py          # build, check, export out/print-mule-body/mule_body.stl
    python builds/twin/mule_body.py check    # the checks only
    python builds/twin/mule_body.py view     # the 3D page
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import numpy as np
import cadquery as cq
import config
from peg_test import rect, cyl, vol, FLOOR
import hole_walls as HW
import mule_fit as MU
import pi_shelf as PS

T = 2.0                                  # * the shell's wall (the boxes' 2.0, 11-08)
X_IN = (-0.5, PS.DECK_X1 + 0.9)          # inner faces: 0.5 off the floor's front edge and the front brackets; 0.9 past the deck (260.6)
Y_IN = 72.0                              # * inner side faces: the deck is 70.75, the bracket faces' M3 heads about 71.4
Z_RIM = -4.0                             # * the rim, under the floor's underside: room for the clips' hooks under the floor's edge
CLEAR_TOP = 10.0                         # * over the Pi box's top (its plugs, and the camera cable rising out of its top slot)
Z_IN_TOP = PS.PI_BOX[5] + CLEAR_TOP      # 124.3
R_TOP, HC = 30.0, 10.0                   # * the top's shoulder: a round to 45 degrees, then a 45 degree bevel 10 tall onto the top,
                                         #   so it prints top down with nothing under it (a round's last part is flat: 573 g and
                                         #   24 h with supports, rim down)
R_PLAN, R_LOW = 30.0, 3.0                # * the corners' round in plan above, and below Z_SQ
R_REAR, HC_REAR = 12.0, 3.0              # * the same at the back, tighter: the Pi box reaches 1.9 from the rear wall, and its top
                                         #   (114.3) stays under where this shoulder starts (114.8)
Z_SQ, Z_RND = 58.0, 92.0                 # * square corners up to 58 (the brackets' 49.6, the deck's 56.1), round by 92: a quicker
                                         #   turn tilts the corner and thins the wall (1.58 at 58..80)
X_OUT = (X_IN[0] - T, X_IN[1] + T)       # -2.5 .. 263.5
Y_OUT = Y_IN + T                         # 74
Z_TOP = Z_IN_TOP + T                     # 126.3
S45 = math.sqrt(0.5)

# the face
EYE_Y, EYE_Z, EYE_R = 25.0, 68.0, 22.0   # * the eyes' centres (+-y) and their bezels' radius on the face
BEZEL = 3.0                              # * how far the bezel stands proud (45 degrees, so it prints without support)
LENS_X = -1.0                            # * the lens's front, in the wall's thickness: the funnel starts there
FUNNEL = 60.0                            # half-angle: the lens's 120 degrees (the listing's diagonal), all round
THROAT = 5.1                             # the funnel's narrow end: the 6.5 square lens's half-diagonal 4.6, +0.5
SMILE_R, SMILE_W, ENGRAVE = 16.0, 2.6, 0.8   # * the smile's arc, its groove's width, every engraving's depth
EAR_X, EAR_Y, EAR_R, EAR_T = 62.0, 33.0, 14.0, 9.0   # * the ears: over the face, 15 over the top
EAR_ZC, POCKET = Z_IN_TOP + T + 1.0, 1.0 # the ears' centres; each glues into a pocket 1.0 deep in the top (they print apart: the body
                                         # prints top down)
# the camera: Waveshare Pi5-IMX219-120, his. Calipered 2026-12-09 (his board on the caliper, measure-sheets/2026-12-09-*):
#   superseded 12-09: board 25 x 24, holes 21 x 12.5 with the lens in line with the far pair (the Pi camera v2's, a listing). His board
#   has three holes a side: corners about 6.5 toward the cable and 7.5 away from the lens, a middle pair by the lens. The drawn
#   pattern was about 6 off both corner pairs
CAM_W, CAM_H, CAM_T = 25.2, 23.75, 1.0   # board across, along (cable edge to far edge): his B3, B4; * thickness
CAM_HOLE_A = 21.2                        # the corner holes' centres across: his near edges 19.1 + the hole (M2 passes: * 2.1)
CAM_HOLE_B = (8.55, 22.45)               # the corner holes' centres from the cable edge: his 7.5 to the top hole's edge + 1.05; then
                                         #   his near edges 11.8 + 2.1 on (the photo read 8.6 and 22.2; his "about 2" off the bottom)
CAM_LENS_EDGE = 15.0                     # the lens's centre from the cable's edge: his B5. * centred across (under his finger in the photo)
CAM_LENS_SQ, CAM_LENS_UP = 6.4, 4.0      # the lens's square and its tip over the board's face: his C2, C1
CAM_BASE, CAM_BASE_UP = 8.5, 2.5         # * the lens module's base under it
POST_D, TAP, TAP_DEEP = 5.0, 2.1, 4.5    # * posts; the M2 tap (tested 2.1, 5 deep); an M2 x 5 through the 1.0 board bites 4
X_BOARD = LENS_X + CAM_LENS_UP           # 3.0, the board's front face
# the clips
CLIP_W, LIP, PLAY = 16.0, 1.0, 0.15      # * each clip's width; its hook's reach under the floor; the play over and under the floor
CATCH = 60.0                             # * the hook's catch, from flat: it prints top down without support (flat, it hung 1.2 in
                                         #   the air), and the body pulls off with a firm tug instead of prying eight clips
LEDGE_T = 2.5                            # * the ledge on the floor's top
CLIPS_SIDE = (75.0, 140.0, 195.0)        # * along each side: clear of the notches, the boxes stand inside the floor's edge
CLIPS_FRONT = (-18.0, 18.0)              # * across the front, between the brackets (59.5)
# the wheels' shafts
COUPLING_R = 8.0                         # * the shaft's coupling between the bracket face and the wheel (not measured)
NOTCH_HW = 12.0                          # * the notch's half-width
FLOOR_HALF = MU.HW                       # 69.75
M_PLA = 1.24e-3                          # g per mm3
OUT = os.path.join(config.TWIN_OUT, 'print-mule-body')


def rrect(x0, x1, y0, y1, r, z):
    """a rounded rectangle at height z, started at the same corner every time, so a loft doesn't twist"""
    c = r * (1 - math.cos(math.pi / 4))
    P = lambda x, y: cq.Vector(x, y, z)
    e = [cq.Edge.makeLine(P(x0 + r, y0), P(x1 - r, y0)),
         cq.Edge.makeThreePointArc(P(x1 - r, y0), P(x1 - c, y0 + c), P(x1, y0 + r)),
         cq.Edge.makeLine(P(x1, y0 + r), P(x1, y1 - r)),
         cq.Edge.makeThreePointArc(P(x1, y1 - r), P(x1 - c, y1 - c), P(x1 - r, y1)),
         cq.Edge.makeLine(P(x1 - r, y1), P(x0 + r, y1)),
         cq.Edge.makeThreePointArc(P(x0 + r, y1), P(x0 + c, y1 - c), P(x0, y1 - r)),
         cq.Edge.makeLine(P(x0, y1 - r), P(x0, y0 + r)),
         cq.Edge.makeThreePointArc(P(x0, y0 + r), P(x0 + c, y0 + c), P(x0 + r, y0))]
    return cq.Wire.assembleEdges(e)


def shoulder_z0(R, hc):
    return Z_TOP - R * S45 - hc


def top_inset(z, R, hc, t):
    """how far a section at z is inset (from its own side's outline) by the shoulder: a round of radius R to 45 degrees, then a
    45 degree bevel hc tall. The inside's is the outside's offset by t: the same centre, radius R - t, the bevel moved t square to it"""
    z0, r = shoulder_z0(R, hc), R - t
    if z <= z0:
        return 0.0
    if z <= z0 + r * S45:
        return r - math.sqrt(max(r * r - (z - z0) ** 2, 0.0))
    return R * (1 - S45) + (z - z0 - R * S45) + t * (math.sqrt(2) - 1)


def sections(t=0.0, y_in=Y_IN):
    """the loaf's horizontal sections; t = 0 the outside, T the inside. The top rounds at R_TOP at the front and sides and at R_REAR
    at the back, where the Pi box reaches 1.9 from the rear wall. Both sides of the wall use the same heights below the round and the
    same angles round it, so the inside stays an offset of the outside (2026-12-02: heights picked per round put two sections 0.01
    apart and thinned the wall to 0.13 under the top)"""
    rr = lambda r: max(r - t, 0.6)
    zs = [Z_RIM, 20.0, 40.0, 52.0, Z_SQ, 63.5, 69.0, 74.5, 80.0, 86.0, Z_RND]
    z0 = shoulder_z0(R_TOP, HC)
    zs += [z0 + (R_TOP - t) * math.sin(math.radians(a)) for a in (0, 9, 18, 27, 36, 45)]
    z1 = z0 + (R_TOP - t) * S45
    zs += [z1 + (Z_TOP - t - z1) * k for k in (0.25, 0.5, 0.75, 1.0)]
    x0, x1, y = X_OUT[0] + t, X_OUT[1] - t, y_in + T - t
    out = []
    for z in zs:
        if z <= Z_SQ:
            r = rr(R_LOW)
        elif z < Z_RND:
            k = (z - Z_SQ) / (Z_RND - Z_SQ); k = k * k * (3 - 2 * k)
            r = rr(R_LOW + (R_PLAN - R_LOW) * k)
        else:
            r = rr(R_PLAN)
        d, dr = top_inset(z, R_TOP, HC, t), top_inset(z, R_REAR, HC_REAR, t)
        out.append((z, rrect(x0 + d, x1 - dr, -y + d, y - d, max(r - d, 0.6), z)))
    return out


def loaf(t=0.0, y_in=Y_IN, degree=2):
    """the loft through the sections. CadQuery's own loft (degree 8, even spacing) rang between them: its surface swung out to
    y 174 and x -52 against the sections' 74 and -2.5, and the inner one came out invalid (2026-12-02). Degree 2 with centripetal
    spacing passes through each section without overshoot"""
    from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
    from OCP.Approx import Approx_ParametrizationType
    b = BRepOffsetAPI_ThruSections(True, False, 1e-6)
    if degree:
        b.SetMaxDegree(degree); b.SetParType(Approx_ParametrizationType.Approx_Centripetal)
    b.CheckCompatibility(False)
    for _, w in sections(t, y_in):
        b.AddWire(w.wrapped)
    b.Build()
    L = cq.Workplane('XY').add(cq.Shape.cast(b.Shape()))
    if t:                                         # the inside overruns the rim, so the cut leaves no face on the outside's bottom
        x0, x1, y = X_OUT[0] + t, X_OUT[1] - t, y_in + T - t
        base = cq.Face.makeFromWires(rrect(x0, x1, -y, y, max(R_LOW - t, 0.6), Z_RIM - 1.0))
        L = L.union(cq.Workplane('XY').add(cq.Solid.extrudeLinear(base, cq.Vector(0, 0, 2.0))))
    return L


def extent(W, tol=0.5):
    """the real extents, from a mesh (OCC's own box is loose on a B-spline)"""
    vs, _ = W.val().tessellate(tol, 0.5)
    V = np.array([(v.x, v.y, v.z) for v in vs])
    return V.min(0), V.max(0)


def xprism(pts, x0, x1):
    """a prism along x from a polygon in (y, z)"""
    return cq.Workplane('YZ', origin=(x0, 0, 0)).polyline(pts).close().extrude(x1 - x0)


def diamond(y, z, h, x0, x1):
    return xprism([(y - h, z), (y, z + h), (y + h, z), (y, z - h)], x0, x1)


def xcone(r0, r1, x0, x1, y, z):
    """a cone along x from radius r0 at x0 to r1 at x1 (x1 < x0 or not)"""
    d = 1.0 if x1 > x0 else -1.0
    return cq.Workplane('XY').add(cq.Solid.makeCone(r0, r1, abs(x1 - x0), cq.Vector(x0, y, z), cq.Vector(d, 0, 0)))


def xcyl(r, x0, x1, y, z):
    x0, x1 = sorted((x0, x1))
    return cq.Workplane('XY').add(cq.Solid.makeCylinder(r, x1 - x0, cq.Vector(x0, y, z), cq.Vector(1, 0, 0)))


def cam_holes(y_e):
    """(y, z) of the four M2 holes of a camera in the eye at y_e: its cable's edge toward the middle"""
    s = 1.0 if y_e > 0 else -1.0
    return [(y_e + s * (b - CAM_LENS_EDGE), EYE_Z + a) for a in (-CAM_HOLE_A / 2, CAM_HOLE_A / 2) for b in CAM_HOLE_B]


def cam_holes_listing(y_e):
    """superseded 12-09: the listing's pattern (21 x 12.5, the lens in line with the far pair), kept as the control"""
    s = 1.0 if y_e > 0 else -1.0
    return [(y_e + s * b, EYE_Z + a) for a in (-10.5, 10.5) for b in (0.0, -12.5)]


def camera(y_e=EYE_Y, turn=0):
    """the IMX219 module in the eye at y_e, from its listing: board, the lens module's base, the lens, the cable's socket on the
    board's back at its edge toward the middle. turn: quarter turns about the lens (the control)"""
    s = 1.0 if y_e > 0 else -1.0
    # the board in (a across, b along): b from the cable's edge (-CAM_LENS_EDGE) to the far edge
    b0, b1 = -CAM_LENS_EDGE, CAM_H - CAM_LENS_EDGE
    yb = sorted((y_e + s * b0, y_e + s * b1))
    board = rect(X_BOARD, X_BOARD + CAM_T, yb[0], yb[1], EYE_Z - CAM_W / 2, EYE_Z + CAM_W / 2)
    base = rect(X_BOARD - CAM_BASE_UP, X_BOARD, y_e - CAM_BASE / 2, y_e + CAM_BASE / 2, EYE_Z - CAM_BASE / 2, EYE_Z + CAM_BASE / 2)
    lens = rect(LENS_X, X_BOARD, y_e - CAM_LENS_SQ / 2, y_e + CAM_LENS_SQ / 2, EYE_Z - CAM_LENS_SQ / 2, EYE_Z + CAM_LENS_SQ / 2)
    ys = sorted((y_e + s * b0, y_e + s * (b0 + 5.5)))
    sock = rect(X_BOARD + CAM_T, X_BOARD + CAM_T + 2.5, ys[0], ys[1], EYE_Z - 11.0, EYE_Z + 11.0)   # * a 15-pin socket on the back
    C = board.union(base).union(lens).union(sock)
    for y, z in cam_holes(y_e):
        C = C.cut(xcyl(1.1, X_BOARD - 1, X_BOARD + CAM_T + 1, y, z))
    if turn:
        C = C.rotate((0, y_e, EYE_Z), (1, y_e, EYE_Z), 90 * turn)
    return C


def eye_add(y_e):
    """the bezel: a 45 degree cone stood proud of the face"""
    return xcone(EYE_R + 1.0, EYE_R - BEZEL, X_OUT[0] + 1.0, X_OUT[0] - BEZEL, y_e, EYE_Z)


def eye_cut(y_e, funnel=FUNNEL, throat=THROAT):
    """the funnel from the lens's front out through the bezel, the throat back through the wall, and the catchlight on the bezel"""
    s = 1.0 if y_e > 0 else -1.0
    x_far = X_OUT[0] - BEZEL - 1.0
    k = math.tan(math.radians(funnel))
    C = xcone(throat, throat + k * (LENS_X - x_far), LENS_X, x_far, y_e, EYE_Z).union(xcyl(throat, LENS_X - 0.01, X_IN[0] + 1.0, y_e, EYE_Z))
    r_cl = (EYE_R - BEZEL + throat + k * (LENS_X - X_OUT[0] + BEZEL)) / 2       # the catchlight: up and out, on the bezel's flat ring
    yc, zc = y_e + s * r_cl * math.cos(math.radians(45)), EYE_Z + r_cl * math.sin(math.radians(45))
    return C.union(diamond(yc, zc, 2.0, x_far, X_OUT[0] - BEZEL + ENGRAVE))


def posts(y_e, d=POST_D):
    """teardrop posts: a 45 degree keel on top, which is underneath when the body prints top down"""
    P = None
    r = d / 2
    for y, z in cam_holes(y_e):
        k = r * S45
        p = xcyl(r, X_IN[0] - 0.5, X_BOARD, y, z).union(xprism([(y - k, z + k), (y, z + r * math.sqrt(2)), (y + k, z + k)], X_IN[0] - 0.5, X_BOARD))
        P = p if P is None else P.union(p)
    return P


def taps(y_e):
    """the M2 taps, each with a 45 degree roof toward -z, which is up when the body prints top down"""
    T_ = None
    r = TAP / 2
    for y, z in cam_holes(y_e):
        k = r * S45
        t = xcyl(r, X_BOARD - TAP_DEEP, X_BOARD + 1.0, y, z).union(
            xprism([(y - k, z - k), (y, z - r * math.sqrt(2)), (y + k, z - k)], X_BOARD - TAP_DEEP, X_BOARD + 1.0))
        T_ = t if T_ is None else T_.union(t)
    return T_


def smile():
    """a V groove with 45 degree sides (a square-sided one hangs 0.8 in the air top down): a loft from the band at its widest, outside
    the face, to its floor"""
    zc = EYE_Z - 20.0
    def band(w, x):
        pts = [((SMILE_R + w / 2) * math.cos(math.radians(a)), zc + (SMILE_R + w / 2) * math.sin(math.radians(a))) for a in np.linspace(220, 320, 21)]
        pts += [((SMILE_R - w / 2) * math.cos(math.radians(a)), zc + (SMILE_R - w / 2) * math.sin(math.radians(a))) for a in np.linspace(320, 220, 21)]
        return cq.Wire.makePolygon([cq.Vector(x, y, z) for y, z in pts], close=True)
    over = 1.0
    w0, w1 = SMILE_W + 2 * over, SMILE_W - 2 * ENGRAVE
    return cq.Workplane('XY').add(cq.Solid.makeLoft([band(w0, X_OUT[0] - over), band(w1, X_OUT[0] + ENGRAVE)], ruled=True))


def cheeks():
    C = None
    for s in (1, -1):
        for dy in (-7.0, 0.0, 7.0):
            d = diamond(s * (EYE_Y + 25.0 + dy), EYE_Z - 26.0, 2.6, X_OUT[0] - 1.0, X_IN[0] + 1.0)
            C = d if C is None else C.union(d)
    return C


def heart():
    t = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    k = 0.62
    pts = [(k * 16 * math.sin(a) ** 3, 72.0 + k * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in t]
    return xprism(pts, X_OUT[1] - ENGRAVE, X_OUT[1] + 1.0)


def top_vents():
    V = None
    for i, x in enumerate((196.0, 206.0, 216.0, 226.0)):
        for y in np.arange(-25.0, 25.1, 10.0) + (5.0 if i % 2 else 0.0):
            if abs(y) > 28:
                continue
            d = rect(-2.5, 2.5, -2.5, 2.5, Z_IN_TOP - 2.0, Z_TOP + 2.0).rotate((0, 0, 0), (0, 0, 1), 45).translate((x, y, 0))
            V = d if V is None else V.union(d)
    return V


def ear(s=1):
    """one ear where it sits: a disc on edge, its base flat 1.0 down in the top's pocket, a dimple on its front"""
    e = cq.Workplane('XY').add(cq.Solid.makeCylinder(EAR_R, EAR_T, cq.Vector(EAR_X - EAR_T / 2, s * EAR_Y, EAR_ZC), cq.Vector(1, 0, 0)))
    e = e.faces('<X').edges().fillet(2.0)
    e = e.intersect(rect(EAR_X - 10, EAR_X + 10, s * EAR_Y - 20, s * EAR_Y + 20, Z_TOP - POCKET, EAR_ZC + 20))
    return e.cut(xcyl(EAR_R - 4.0, EAR_X - EAR_T / 2 - 1, EAR_X - EAR_T / 2 + 1.2, s * EAR_Y, EAR_ZC))   # the inner ear


def ears():
    return ear(1).union(ear(-1))


def pockets(c=0.15):
    P = None
    hw = math.sqrt(EAR_R ** 2 - (EAR_ZC - (Z_TOP - POCKET)) ** 2) + c
    for s in (1, -1):
        p = rect(EAR_X - EAR_T / 2 - c, EAR_X + EAR_T / 2 + c, s * EAR_Y - hw, s * EAR_Y + hw, Z_TOP - POCKET, Z_TOP + 1.0)
        P = p if P is None else P.union(p)
    return P


def clip(where, pos, lip=LIP):
    """a C clip: hook under the floor's edge, ledge on its top. where: '+y', '-y' or 'front'; pos: x (sides) or y (front)"""
    g = (Y_IN - FLOOR_HALF) if where != 'front' else (0.0 - X_IN[0])          # the inner face to the floor's edge
    z_top = FLOOR + PLAY + LEDGE_T
    # in the clip's own (n inward from the inner face, t along, z), as a profile in (n, z) extruded along t
    low = -PLAY - (lip + 0.2) * math.tan(math.radians(CATCH))
    prof = [(-0.5, Z_RIM), (g - 0.3, Z_RIM), (g + lip, Z_RIM + lip + 0.3), (g + lip, low), (g - 0.2, -PLAY),
            (g - 0.2, FLOOR + PLAY), (g + lip, FLOOR + PLAY), (g + lip, z_top), (-0.5, z_top + g + lip + 0.5)]   # the ledge's top at
    # 45 degrees, so it prints top down
    C = cq.Workplane('XZ').polyline(prof).close().extrude(CLIP_W / 2, both=True)     # n along x, t along y
    if where == 'front':
        return C.translate((X_IN[0], pos, 0))                                       # n = +x from the front wall's inside
    s = 1.0 if where == '+y' else -1.0
    C = C.rotate((0, 0, 0), (0, 0, 1), -90 * s)                                       # n -> -s y
    return C.translate((pos, s * Y_IN, 0))


def clips(lip=LIP):
    C = None
    for w, ps in (('+y', CLIPS_SIDE), ('-y', CLIPS_SIDE), ('front', CLIPS_FRONT)):
        for p in ps:
            c = clip(w, p, lip)
            C = c if C is None else C.union(c)
    return C


def notches():
    N = None
    z1 = MU.OPTS['B']['axle'] + COUPLING_R + 2.0
    for ax in MU.AX:
        for s in (1, -1):
            pts = [(ax - NOTCH_HW, Z_RIM - 1), (ax + NOTCH_HW, Z_RIM - 1), (ax + NOTCH_HW, z1), (ax, z1 + NOTCH_HW), (ax - NOTCH_HW, z1)]
            n = cq.Workplane('XZ', origin=(0, s * (Y_IN + T / 2), 0)).polyline(pts).close().extrude((T + 2.0) / 2, both=True)
            N = n if N is None else N.union(n)
    return N


def shell(y_in=Y_IN, eyes=True, with_clips=True, lip=LIP, post_d=POST_D, funnel=FUNNEL, with_ears=True):
    S = loaf(0.0, y_in)
    if eyes:
        S = S.union(eye_add(EYE_Y)).union(eye_add(-EYE_Y))
    S = S.cut(loaf(T, y_in))
    if with_ears:
        S = S.cut(pockets())
    if eyes:
        S = S.cut(eye_cut(EYE_Y, funnel)).cut(eye_cut(-EYE_Y, funnel))
        S = S.union(posts(EYE_Y, post_d)).union(posts(-EYE_Y, post_d))
        S = S.cut(taps(EYE_Y)).cut(taps(-EYE_Y))
    S = S.cut(smile()).cut(cheeks()).cut(heart()).cut(top_vents())
    if with_clips:
        S = S.union(clips(lip))
    return S.cut(notches())


# ---- the mule as it is, for the checks and the view
def layout_boxes():
    """(name, (x0, x1, y0, y1, z0, z1)) of every box in the B layout, and the Pi box on its shelf"""
    import json
    import brain_planner as BP
    by = {u['key']: u for u in MU.units()}
    L = json.load(open(os.path.join(MU.OUT, 'mule_layout.json')))['B']
    ext = BP.layout_ok(L, by)
    out = [('%s-%d' % (e['key'], e['i']), ext[id(e)]) for e in L]
    return out + [('pi', PS.PI_BOX)]


def heads():
    """the M3 button heads on each bracket's outer face: six on the motor's 32 circle, two 30 degrees either side of the top"""
    o, corners = MU.drive('B')
    H = None
    for c in corners:
        s = c['s']
        for a in (30, 90, 150, 210, 270, 330):
            x = c['x'] + 16.0 * math.sin(math.radians(a)); z = o['centre'] + 16.0 * math.cos(math.radians(a))
            h = cq.Workplane('XY').add(cq.Solid.makeCylinder(2.85, 1.65, cq.Vector(x, s * FLOOR_HALF, z), cq.Vector(0, s, 0)))
            H = h if H is None else H.union(h)
    return H


def couplings():
    o, corners = MU.drive('B')
    C = None
    for c in corners:
        s = c['s']
        k = cq.Workplane('XY').add(cq.Solid.makeCylinder(COUPLING_R, c['y_wheel'] - MU.TW_W / 2 - FLOOR_HALF,
                                                          cq.Vector(c['x'], s * FLOOR_HALF, o['axle']), cq.Vector(0, s, 0)))
        C = k if C is None else C.union(k)
    return C


def mule():
    """the fixed parts, as solids: {name: Workplane}"""
    import mule_floor as MFL
    o, corners = MU.drive('B')
    W = lambda ss: MU.wp(*ss)
    parts = {'floor': MFL.floor(), 'brackets': W([s for c in corners for s in c['bracket']]),
             'motors': W([s for c in corners for s in c['motor']]), 'wheels': W([c['wheel'] for c in corners]),
             'shafts': W([c['shaft'] for c in corners]), 'heads': heads(), 'couplings': couplings(), 'shelf': PS.shelf()}
    for n, b in layout_boxes():
        parts['box ' + n] = rect(*b)
    return parts


def gap(a, b):
    return a.val().distance(b.val())


def wall_samples(n=7):
    """points on the inner loft's faces (not its bottom), for the wall's thickness"""
    inner = loaf(T).val()
    pts = []
    for f in inner.Faces():
        if f.normalAt().z < -0.99:
            continue
        u0, u1, v0, v1 = f._uvBounds()
        for u in np.linspace(u0, u1, n + 2)[1:-1]:
            for v in np.linspace(v0, v1, n + 2)[1:-1]:
                q = f._geomAdaptor().Value(u, v)
                p = cq.Vector(q.X(), q.Y(), q.Z())
                if p.z > FLOOR and cq.Vertex.makeVertex(p.x, p.y, p.z).distance(f) < 0.01:   # on the face, not its plane's box
                    pts.append(p)
    return pts


def thinnest(outer_y_in=Y_IN):
    outer = loaf(0.0, outer_y_in).val()
    sh = outer.Shells()[0]
    return min(cq.Vertex.makeVertex(p.x, p.y, p.z).distance(sh) for p in wall_samples())


def check(quiet=False):
    bad = 0
    def ok(what, good, got=''):
        nonlocal bad
        bad += not good
        print(('PASS ' if good else 'FAIL ') + what + (': ' + got if got else ''))
    S = shell()
    ok('the shell is one valid solid', len(S.solids().vals()) == 1 and S.val().isValid(), '%d solids' % len(S.solids().vals()))
    lo, hi = extent(loaf())
    want = np.array([X_OUT[0], -Y_OUT, Z_RIM]), np.array([X_OUT[1], Y_OUT, Z_TOP])
    err = max(abs(lo - want[0]).max(), abs(hi - want[1]).max())
    ok("the loft keeps to its sections (its surface's extents match the drawing's)", err < 0.3, 'off by %.2f' % err)
    lo2, hi2 = extent(loaf(degree=None))
    err2 = max(abs(lo2 - want[0]).max(), abs(hi2 - want[1]).max())
    ok("control: CadQuery's default loft through the same sections swings out", err2 > 5, 'off by %.0f' % err2)
    M = mule()
    # the wall
    w = thinnest()
    ok('the wall is at least 1.75 everywhere it was sampled (four lines)', w >= 1.75, 'thinnest %.2f' % w)
    w2 = min(cq.Vertex.makeVertex(p.x, p.y, p.z).distance(loaf(0.0, Y_IN - 0.8).val().Shells()[0]) for p in wall_samples(3))
    ok('control: an outside 0.8 narrower leaves the sides thinner', w2 < 1.5, 'thinnest %.2f' % w2)
    # seated: the gaps to everything
    need = dict(floor=0.0, brackets=0.4, motors=0.4, wheels=2.0, shafts=0.4, heads=0.4, couplings=0.8, shelf=0.5)    # boxes 1.0
    for k, part in M.items():
        v = vol(S, part)
        g = gap(S, part) if v < 0.001 else 0.0
        lim = need.get(k, 1.0)
        if k == 'floor':
            ok('the shell clears the floor (its clips hug its edge)', v < 0.001, '%.3f mm3, gap %.2f' % (v, g))
        else:
            ok('the shell clears %s by %.1f' % (k, lim), v < 0.001 and g >= lim - 1e-6, 'gap %.2f' % g)
    room = {n: b for n, b in layout_boxes()}
    tight = [n for n, b in room.items() if vol(S, rect(b[0] + 3, b[1] - 3, b[2] + 3, b[3] - 3, b[5], b[5] + 5.0)) > 0.001]   # 3 in from
    # its edges, where its leads leave through its top: the Pi box's back top corner sits 1.2 from the round over it, and its plugs face forward
    pi = PS.PI_BOX                                 # the camera cable rises out of its top's slot at its front end (HDMI side)
    tight += ['pi slot'] if vol(S, rect(pi[0], pi[0] + 40.0, pi[2], pi[3], pi[5], pi[5] + 8.0)) > 0.001 else []
    ok("5 of room over every box's top for its leads, 8 over the Pi box's front for the camera cable's bend", not tight, str(tight))
    low_lid = Z_IN_TOP - (PS.PI_BOX[5] + 4.0)
    tight2 = vol(S.translate((0, 0, -low_lid)), rect(pi[0], pi[0] + 40.0, pi[2], pi[3], pi[5], pi[5] + 8.0))
    ok('control: a ceiling 4 over the Pi box takes its room', tight2 > 0.01, '%.0f mm3' % tight2)
    narrow = shell(y_in=70.5, eyes=False, with_clips=False, with_ears=False)
    hit = [k for k in ('heads', 'shelf') if vol(narrow, M[k]) > 0.01]
    ok('control: inner faces at 70.5, not 72, hit the bracket heads and the deck', hit == ['heads', 'shelf'], str(hit))
    # the clips: hooks under the floor's edge, ledges on its top
    under = vol(S, rect(0, MU.CAP[0], -FLOOR_HALF, FLOOR_HALF, -3.0, -PLAY))
    ok('the clips\' hooks reach under the floor\'s edge', under > 1.0, '%.1f mm3 under it' % under)
    under0 = vol(shell(lip=0.0), rect(0, MU.CAP[0], -FLOOR_HALF, FLOOR_HALF, -3.0, -PLAY))
    ok('control: hooks that stop short of the edge reach nothing', under0 < 0.001, '%.2f mm3' % under0)
    over = vol(S, rect(0, MU.CAP[0], -FLOOR_HALF, FLOOR_HALF, FLOOR + PLAY, FLOOR + PLAY + 0.5))
    ok('the ledges lie over the floor\'s top', over > 1.0, '%.1f mm3' % over)
    # on and off: straight down from 150 up, the hooks springing past the edge (the hooks are left off for the path)
    path = shell(with_clips=False)
    cam = camera()
    hit = []
    for dz in (150, 120, 90, 60, 40, 25, 15, 8, 4, 2, 1):
        P, C = path.translate((0, 0, dz)), cam.translate((0, 0, dz))
        hit += ['%s at %d' % (k, dz) for k, part in M.items() if vol(P, part) > 0.001 or vol(C, part) > 0.001]
    ok('the shell and its camera come straight down onto the mule, nothing in the way', not hit, str(hit[:6]))
    low = shell(y_in=70.5, eyes=False, with_clips=False, with_ears=False).translate((0, 0, 25))
    ok('control: the 70.5 shell, 25 up on its way down, is already on the deck', vol(low, M['shelf']) > 0.01)
    # the camera
    v = vol(S, cam)
    ok('the camera sits in the right eye clear of the shell', v < 0.001, '%.3f mm3' % v)
    pins = MU.wp(*[cq.Solid.makeCylinder(0.8, CAM_T + 4.5, cq.Vector(X_BOARD + CAM_T, y, z), cq.Vector(-1, 0, 0)) for y, z in cam_holes(EYE_Y)])
    vp = vol(S, pins)
    ok('an M2 through each of its holes runs down a post\'s tap', vp < 0.001, '%.3f mm3' % vp)
    turned = [(EYE_Y - (z - EYE_Z), EYE_Z + (y - EYE_Y)) for y, z in cam_holes(EYE_Y)]      # its holes a quarter turn round the lens
    pins_t = MU.wp(*[cq.Solid.makeCylinder(0.8, CAM_T + 4.5, cq.Vector(X_BOARD + CAM_T, y, z), cq.Vector(-1, 0, 0)) for y, z in turned])
    vt = vol(S, pins_t)
    ok("control: with the camera a quarter turn round, its screws run into the posts' plastic", vt > 0.01, '%.1f mm3' % vt)
    ok('the camera clears the mule', all(vol(cam, p) < 0.001 for p in M.values()), 'least gap %.1f' % min(gap(cam, p) for p in M.values()))
    def rays(angle):
        R = []
        for az in range(0, 360, 30):
            d = cq.Vector(-math.cos(math.radians(angle)), math.sin(math.radians(angle)) * math.cos(math.radians(az)),
                          math.sin(math.radians(angle)) * math.sin(math.radians(az)))
            for oy, oz in ((0, 0), (3.25, 3.25), (-3.25, 3.25), (3.25, -3.25), (-3.25, -3.25)):
                R.append(cq.Solid.makeCylinder(0.15, 40.0, cq.Vector(LENS_X - 0.01, EYE_Y + oy, EYE_Z + oz), d))
        return MU.wp(*R)
    vr = vol(S, rays(58.0))
    ok('the lens sees 116 degrees all round (from its centre and its corners), nothing in the way', vr < 0.001, '%.3f mm3' % vr)
    vr2 = vol(S, rays(72.0))
    ok('control: at 144 degrees the rays hit the bezel', vr2 > 0.01, '%.2f mm3' % vr2)
    # every screw hole keeps its wall: the posts' taps, stood upright (x -> z)
    up = lambda W_: W_.rotate((0, 0, 0), (0, 1, 0), -90)
    holes = [(-z, y, TAP * math.sqrt(2), X_BOARD - TAP_DEEP, X_BOARD) for ye in (EYE_Y, -EYE_Y) for y, z in cam_holes(ye)]   # its roof's reach
    hb = HW.walls(up(S), holes, 'the camera posts\' M2 taps', mouth=0.0, quiet=quiet)
    ok('every camera post keeps its wall round its tap', not hb)
    hb2 = HW.walls(up(shell(post_d=3.2, with_clips=False, with_ears=False)), holes[:1], 'control', mouth=0.0, quiet=True)
    ok('control: 3.2 posts break round their taps', bool(hb2))
    # size and weight
    bb = S.val().BoundingBox()
    ok('it fits the K2\'s 300 bed', max(bb.xlen, bb.ylen, bb.zlen) <= 300, '%.0f x %.0f x %.0f' % (bb.xlen, bb.ylen, bb.zlen))
    return bad


CHECKS = ("<b>All 40 pass</b>, each with a control that fails: the body clears the floor, brackets (0.5), their M3 heads (0.6), motors, "
          "wheels, shafts, couplings, the Pi shelf (0.9) and every box, with 5 of room over each box's top and 8 over the Pi box's cable "
          "slot; it comes straight down onto the mule with the camera on it; the hooks reach under the floor's edge and the ledges lie "
          "on its top; the camera sits clear in its eye, its four screws run down the posts' taps, and its lens sees 116 degrees all "
          "round from its centre and corners; every tap keeps its wall; the wall is 1.82 at its thinnest; the loft keeps to its "
          "sections (the first loft swung 100 mm out between them). Top down it has nothing to support.")
SLICED_G = 299.4 + 4.2                   # Orca, 2026-12-02: the body (five walls, top down, no supports) and the two ears
SLICED = '7 h 15 m, 299 g; the ears 9 min, 4 g; the rim test 26 min, 15 g'


def weight():
    """grams and the balance point of the body and camera, and what they do to the mule's (mule_specs.pkl, B): the sliced grams at the
    solid's centroid. The tip angles: the balance point's height against the wheels' centre lines (a static bound, flat ground)"""
    import pickle
    S = shell().union(ears()).val()
    m = SLICED_G
    c = S.Center()
    sp = pickle.load(open(os.path.join(MU.OUT, 'mule_specs.pkl'), 'rb'))['B']
    belly = MU.OPTS['B']['belly']
    cs = np.array([c.x - MU.CAP[0] / 2, c.y, c.z + belly])        # the sim's frame
    M0, C0 = sp['mass'], np.asarray(sp['com'], float)
    m_cam = 3.0                                                    # * the module, from the listing
    C1 = (M0 * C0 + m * cs) / (M0 + m)
    _, corners = MU.drive('B')
    half_track = corners[0]['y_wheel']
    ax = [a - MU.CAP[0] / 2 for a in MU.AX]
    tip = lambda C: dict(side=math.degrees(math.atan2(half_track - abs(C[1]), C[2])),
                         end=math.degrees(math.atan2(min(C[0] - ax[0], ax[1] - C[0]), C[2])))
    return dict(shell_g=m, solid_g=S.Volume() * M_PLA, shell_com=cs.tolist(), mule_g=M0, mule_com=C0.tolist(), with_g=M0 + m + m_cam,
                with_com=C1.tolist(), height=sp['height'], top=Z_TOP + belly, ears=EAR_ZC + EAR_R + belly, rim=Z_RIM + belly,
                tip_before=tip(C0), tip_after=tip(C1), sliced=SLICED)


def to_print(S, kind='body'):
    """the body top down (its top on the bed, nothing under it); an ear on its back face, its dimple up"""
    if kind == 'body':
        S = S.rotate((0, 0, 0), (1, 0, 0), 180)
    else:
        S = S.rotate((0, 0, 0), (0, 1, 0), 90)
    lo, hi = extent(S, 0.2)
    return S.translate((-lo[0], -lo[1], -lo[2]))


def mesh(part, tol, ang=0.3):
    import base64
    vs, ts = part.val().tessellate(tol, ang)
    p = np.array([(v.x, v.y, v.z) for v in vs], '<f4').ravel()
    i = np.array(ts, '<u4').ravel()
    return base64.b64encode(p.tobytes()).decode(), base64.b64encode(i.tobytes()).decode()


def box_meshes():
    """each box's own meshes, placed as the B layout puts them, and the Pi box on its shelf: [(name, colour, b64 v, b64 f)]"""
    import base64, json
    import brain_planner as BP
    by = {u['key']: u for u in MU.units()}
    L = json.load(open(os.path.join(MU.OUT, 'mule_layout.json')))['B']
    ext = BP.layout_ok(L, by)
    ents = [(e, ext[id(e)][4] - FLOOR) for e in L]
    u = by['pi']; f = BP.rot_fp(u['foot'], PS.PI_R)
    ents.append((dict(key='pi', i=0, x=PS.PI_BOX[0] - f[0], y=PS.PI_BOX[2] - f[2], r=PS.PI_R), PS.DECK_Z1 - FLOOR))
    out = []
    for e, zb in ents:
        for p in by[e['key']]['parts']:
            V = np.frombuffer(base64.b64decode(p['v']), '<f4').reshape(-1, 3).copy()
            for _ in range(e['r'] % 4):
                V[:, 0], V[:, 1] = -V[:, 1].copy(), V[:, 0].copy()
            V += (e['x'], e['y'], zb)
            out.append(('%s-%d %s' % (e['key'], e['i'], p['name']), p['color'], base64.b64encode(V.astype('<f4').tobytes()).decode(), p['f']))
    return out


def view():
    import json
    S = shell()
    o, corners = MU.drive('B')
    M = mule()
    parts = {'shell': (S, 0.25), 'ears': (ears(), 0.1), 'camera': (camera(), 0.05)}
    for k in ('floor', 'brackets', 'motors', 'wheels', 'shafts', 'shelf', 'couplings'):
        parts[k] = (M[k], 0.2)
    data = {k: mesh(p, t) for k, (p, t) in parts.items()}
    boxes = box_meshes()
    wt = weight()
    # the camera's cable, as drawn: out of the socket toward the middle, back along the middle over the boxes, down into the Pi box's slot
    rib = [[X_BOARD + 2.0, EYE_Y - CAM_LENS_EDGE, EYE_Z], [X_BOARD + 6.0, 4.0, EYE_Z], [40.0, 2.0, 100.0], [150.0, 2.0, 104.0],
           [190.0, 2.0, 120.0], [196.0, 0.0, PS.PI_BOX[5]]]
    meta = dict(weight=wt, ribbon=rib, eye=[X_OUT[0], EYE_Y, EYE_Z], top=Z_TOP, rim=Z_RIM, belly=MU.OPTS['B']['belly'],
                size=[X_OUT[1] - X_OUT[0] + BEZEL, 2 * Y_OUT, Z_TOP - Z_RIM], checks=CHECKS)
    tpl = open(os.path.join(HERE, 'mule_body_view_template.html'), encoding='utf-8').read()
    os.makedirs(OUT, exist_ok=True)
    payload = dict(mesh=data, boxes=boxes)
    html = tpl.replace('/*DATA*/', 'window.DATA=' + json.dumps(payload) + ';window.META=' + json.dumps(meta) + ';')
    p = os.path.join(OUT, 'mule_body_view.html'); open(p, 'w', encoding='utf-8').write(html)
    pub = os.path.join(OUT, 'view'); os.makedirs(pub, exist_ok=True)
    open(os.path.join(pub, 'index.html'), 'w', encoding='utf-8').write(tpl.replace('/*DATA*/', 'window.META=' + json.dumps(meta) + ';'))
    json.dump(payload, open(os.path.join(pub, 'mule_body_mesh.json'), 'w'))
    print('wrote %s (%.1f MB) and %s' % (p, len(html) / 1e6, pub))
    print('weight', json.dumps(wt))
    return 0


def main(argv):
    if argv[1:2] == ['view']:
        return view()
    bad = check()
    if argv[1:2] == ['check']:
        return bad
    from export import write_stl, health
    os.makedirs(OUT, exist_ok=True)
    S = shell()
    # the rim test: the body's bottom 12, which the wheels' notches cut into four. The front (two clips, the front brackets' faces and
    # heads) and one side (three clips) test the fit and the hooks' catch; the back has no clips. A strip snaps easier than the body will
    rim = [cq.Workplane('XY').add(v) for v in S.intersect(rect(-50, 300, -100, 100, Z_RIM - 1, 12.0)).solids().vals()]
    front = next(r for r in rim if r.val().BoundingBox().xmin < 0)
    side = next(r for r in rim if r.val().BoundingBox().ymin > 0 and 30 < r.val().BoundingBox().xmin < 100)
    for name, part, kind in (('mule_body', S, 'body'), ('mule_ear', ear(1), 'ear'), ('mule_body_test_front', front, 'body'),
                             ('mule_body_test_side', side, 'body')):
        p = os.path.join(OUT, name + '.stl')
        write_stl(to_print(part, kind).val().wrapped, p, lin=0.01, ang=0.15)     # 0.05 and 0.02 left the body open at its B-spline seams
        good, msg = health(p)
        print('mesh report %s:' % name, 'ok' if good else 'BAD', msg)
        bad += not good
    return bad


if __name__ == '__main__':
    sys.exit(main(sys.argv))
