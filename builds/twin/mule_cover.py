"""The mule's cover, third look: a yellow and black working beetle (2026-12-05, a concept to judge the look, not yet for the printer).

Zach, after the first body and the beetle ("pretty ugly, we need to revisit those"): three reference photos of working UGVs (a yellow
one with a red stop button, an olive one with rails, a black rover with a camera mast), then "a mix of yellow and black make it beetle
like". Read together: the UGVs' slab sides, chamfered ends, flat deck and bolted plates, with a beetle's carapace over the wheels and its
colours. The Pi end is the front now (12-05), and the camera goes there.

The requirement (from his words since 11-29): it hides the wires and keeps them out of the wheels; the camera looks out of the Pi end;
it lifts off in one move; it doesn't cost the mule its climb (21 mm in the sim) or its turn; it looks good for the pitch. What would kill
it: a wheel or step that hits it first, a clash with the Pi box or its plugs, or a cover too big for the K2's bed.

The shape: three prisms intersected, so every face is flat and the wall is the same everywhere: a cross-section (flat deck, 45 degree
chamfers, slab sides straight down to a rim beside the floor), a side profile (chamfered ends, raised over the ground at both ends so a
step meets the wheels first), and a plan (cut corners). The whole cover stays inside the wheels' inner faces, so bigger wheels or a track
go on without touching it (his call, 12-05: the fenders over the wheels "block our ability to put on larger wheels for more future
tests"). An arch round each wheel's hub opens the side. The yellow shell is the wing covers; black plates make the rest of the beetle: the head (the face, with the camera's eye and two
eye-spots), the pronotum (the shield behind the head, on the deck's flat over the Pi box, vented), the seam between the wing covers (a strip
down the back, which slopes down to the tail as a beetle's does) and the tail. (First drawn with one wide plate down a flat deck: it read
as a yellow toaster, 12-05.) M3 screws tap into PLA bosses (3.1, the screw
plate's tested tap).

Frame: the mule fit's (x from the floor's back edge to the Pi end, y across, z up from the floor's underside; the ground at z -11.15).
* = picked.   python builds/twin/mule_cover.py [check|view]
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
import mule_beetle as BE
import hole_walls as HW

T = 2.0                                  # * the wall (the boxes' and the beetle's)
T_FACE = 4.0                             # * the front wall: the camera's posts and the head's screws tap into it
Z_RIM = -4.0                             # * the rim beside the floor, 7 off the ground (the beetle's)
Z_TOP = 127.0                            # * the deck's top: the Pi box's top 114.3, 10.7 under the deck's underside (the beetle's 10)
# the cross-section, one side, outside: deck edge, chamfer foot, then the slab side down to the rim
Y_SIDE = 78.0                            # * the sides' outer face: 4.25 inside the wheels' inner faces (82.25), the clips' webs 72..78
SECTION = [(50.0, Z_TOP), (Y_SIDE, 99.0), (Y_SIDE, Z_RIM)]
# * superseded 12-05 (the fenders over the wheels), kept as the control for the outboard check
SECTION_FENDERS = [(56.0, Z_TOP), (108.0, 76.0), (114.0, 70.0), (114.0, 58.0), (78.0, Z_RIM)]
Y_WHEEL_IN = 82.25                       # the wheels' inner faces (y_wheel 95.75 less half the 27 tread)
# the side profile, outside (x, z): the back, the deck, the front
BACK_TOP = (30.0, 110.0)                 # * where the back's slope meets the tail's chamfer: 13 over the PCA box under it
FLAT_X = 186.0                           # * the deck's flat starts here, over the Pi box (185.5)
CHIN_IN = 1.5                            # * the back's chin keeps this inside the path a step's edge takes round the back wheel
CHIN_X = -2.5                            # * where the chin meets the floor's end: its inside face 0.5 off the floor and the brackets (x 0)
FRONT_Z = 2.6                            # superseded 12-06 by the nose's curve (_nose): the front wall came down to the floor's top; the Pi box (259.6) and shelf (260.6) stand past
                                         #   the floor's end, so nothing may tuck under them: the shell lifts straight off
def _chin():
    """the back's lower edge (12-06, "a better shape not a cut"): an arc round the back axle, CHIN_IN inside the wheel's radius, from
    the back face's chamfer down to the floor's end. A step's edge rides round the wheel as it climbs (backing up), so the shell stays
    clear of it all the way, not only at first touch"""
    ax, az, r = 20.0, 22.6, MU.R_W - CHIN_IN                       # the back axle (mule_fit.drive('B')), the kit wheel
    a0, a1 = math.atan2(-(az - (az - math.sqrt(r * r - (ax + 12.0) ** 2))), -(ax + 12.0)), math.atan2(-math.sqrt(r * r - (ax - CHIN_X) ** 2), CHIN_X - ax)
    return [(ax + r * math.cos(a0 + (a1 - a0) * i / 12), az + r * math.sin(a0 + (a1 - a0) * i / 12)) for i in range(13)]
R_W100 = 50.0                            # the 100 mm wheel (his pick, 12-06; mule_wheels.py), on the same axles
NOSE_GAP = 6.0                           # * the front's lower curve (12-06, "make that a curve", "behind the wheels so they can properly
                                         #   touch a lip", shaped for the 100 mm wheels): round the front axle, 6 inside the tyre's
                                         #   outline (the old wells' 6), from the chamfer down to the rim
def _nose():
    ax, az, r = 230.0, 22.6, R_W100 - NOSE_GAP
    # where the circle meets the chamfer (274, 42) -> (266, 12)
    (x0, z0), (x1, z1) = (274.0, 42.0), (266.0, 12.0)
    A = (x1 - x0) ** 2 + (z1 - z0) ** 2; B = 2 * ((x0 - ax) * (x1 - x0) + (z0 - az) * (z1 - z0)); C = (x0 - ax) ** 2 + (z0 - az) ** 2 - r * r
    t = (-B - math.sqrt(B * B - 4 * A * C)) / (2 * A)
    a0 = math.atan2((z0 + t * (z1 - z0)) - az, (x0 + t * (x1 - x0)) - ax)
    a1 = math.atan2(Z_RIM - 1.0 - az, math.sqrt(r * r - (Z_RIM - 1.0 - az) ** 2))
    return [(ax + r * math.cos(a), az + r * math.sin(a)) for a in np.linspace(a0, a1, 16)]
PROFILE = [(CHIN_X, -30.0)] + _chin()[::-1] + [(-20.0, 40.0), (-20.0, 80.0), BACK_TOP, (FLAT_X, Z_TOP), (260.0, Z_TOP), (274.0, 112.0),
           (274.0, 42.0)] + _nose() + [(_nose()[-1][0], -30.0)]
PROFILE_OLD = [(-12.0, -30.0), (-12.0, 12.0), (-20.0, 40.0), (-20.0, 80.0), BACK_TOP, (FLAT_X, Z_TOP), (260.0, Z_TOP), (274.0, 112.0),
               (274.0, 42.0), (266.0, 12.0), (266.0, -30.0)]   # superseded 12-06: both ends straight down, then cut open below z 12
# past each end's wheel the shell stops at z 12, over a 21 mm step's top (9.85), so climbing it or backing up it meets the wheels first:
# the front wheel touches the edge at x 261.3, the back one at -11.3. (A skirt wall there can't be: the Pi shelf is at 260.6)
END_OPEN = (-9.0, 258.0, 12.0)           # superseded 12-06 ("a better shape not a cut"): open below z 12 behind x -9 and ahead of x 258
PLAN = [(-20.0, -56.0), (-4.0, -Y_SIDE), (260.0, -Y_SIDE), (274.0, -64.0), (274.0, 64.0), (260.0, Y_SIDE), (-4.0, Y_SIDE), (-20.0, 56.0)]   # * the back narrows, the wing covers' tips; the corner starts behind the bracket heads (x 1.1, y 71.4: from x 6 it came 0.27 off them)
PLAN_FENDERS = [(-20.0, -64.0), (24.0, -116.0), (246.0, -116.0), (274.0, -84.0), (274.0, 84.0), (246.0, 116.0), (24.0, 116.0), (-20.0, 64.0)]
X_BACK, X_FRONT = -20.0, 274.0
WELL_R = MU.R_W + 6.0                    # superseded 12-06 as a cut ("close those up"): 6 round each tyre (the beetle's), an arch 80 across
                                         # though the sides now stop inside the wheels; kept for the beetle's well check
SLOT_R = 9.0                             # * the coupling slots (12-06): the brass coupling's 8 radius + 1, open down so the shell lowers on
CLIPS = (85.0, 125.0, 165.0)             # superseded 12-05 ("the connection on the bottom looks somewhat brittle"): the belly holds it now
# the belly: the second piece, under the floor. **Superseded 2026-12-06** by mule_floor_thick.py (the floor grown down into it); kept as its source (his: "two pieces one under one above ... more sturdy and not have the nuts drag")
NUT_DROP = 4.0                           # * the room under the floor: an M3 nut 2.4 and the screw's end past it, "maybe a mm at most"
                                         #   (his estimate, 12-05), with 0.6 to spare; the one or two screws he picked too long come out
T_BELLY = 2.0                            # * the belly's plate: its top at z -4 (the shell's rim sits on it), its bottom at -6, 5.15 off the ground
BELLY_X = (0.0, 250.0)                   # under the floor, end to end
PAD_R = 5.0                              # * pads up to the floor's underside round each of the belly's screws
REAR_SCREWS = [(7.5, -22.5), (7.5, 22.5), (22.5, -22.5), (22.5, 22.5)]   # the floor's only lattice holes with nothing in or over them
                                         # (the fit's layout): M3 x 10 up from under the belly, a nut on the floor's top
FRONT_SCREWS = None                      # the Pi shelf's four feet (pi_shelf.FEET): its M3 x 12 become M3 x 14 through the belly, 8 into its
                                         # 9.4 tapped columns
CB_D, CB_DEEP = 6.2, 2.0                 # a button head's counterbore from under: the 5.7 head, 1.65 tall, sits flush (0.25 a side, the
                                         #   tested head-in-bore fit)
SKIN = 0.2                               # * one bridged layer over each counterbore, poked through by the screw: the step round the hole
                                         #   would hang free with the belly printed bottom down (L28)
LIPS = (95.0, 155.0)                     # * lips up from the belly's sides, between the wheels: each takes a side screw from outside
LIP_W, LIP_TOP = 16.0, 10.0              # * a lip's length along x and its top
LIP_Y = (70.25, 75.7)                    # outside the floor's edge (69.75) by 0.5, inside the shell's wall (76) by 0.3
SIDE_Z = 4.0                             # * the side screws' height: M3 x 6 through the wall into a nut dropped in the lip's slot
NUT_SLOT = (72.0, 74.6, 5.9)             # * the slot: y from, to, and its width along x (an M3 nut's 5.5 flats + 0.2 a side; its 6.35
                                         #   corners still can't turn in it)
CAM_Z = 92.0                             # * the lens's centre: its board's cable edge up at 106.5, the cable runs back over the Pi box
LENS_IN = 1.3                            # * the lens's front behind the front wall's face (the beetle's)
PLATE_T = 3.0                            # * the black plates
PRONOTUM = (FLAT_X + 0.5, 258.0, 48.0)   # * x from, to, half-width (the deck's flat is +-50)
SEAMS = [(38.0, 58.0), (166.0, FLAT_X - 0.5)]   # * the seam's two pieces, either side of the tag (x from, to, along the slope)
SEAM_HW = 7.0                            # * the seam's half-width
R_PLATE, R_EDGE = 8.0, 1.2               # * the plates' corners in outline, and their top edges (rounded, his call 12-05: "more rounded
                                         #   shapes over hard corners for the black plates")
# the tag on the back: AprilTag 36h11 #0, made by OpenCV 4.6 on the Pi and read back by its detector (12-05). 1 = white. With the
# white ring round it, 10 x 10 cells; printed as a black plate with the white cells standing 0.6 proud (a filament swap at that layer)
TAG_BITS = ['00000000', '00010000', '00110100', '00001010', '00001100', '01011100', '01010110', '00000000']
TAG_CELL = 8.0                           # * 80 across with its white ring; the black square 64
TAG_XC, TAG_HALF = 112.0, 50.0           # * the plate's centre (x) and half-size (along the slope and across)
TAG_RAISE = 1.0                          # the white cells' height: five 0.2 layers after the swap. 0.6 (three, 12-11) was "slightly see
                                         # through causing a dimmed effect"; his call: "another layer or two". Not regenerated yet (no reprint)
HEAD = (56.0, 44.0, 110.0)               # * the head: half-width, bottom, top (on the front face's flat, z 42..112, at x 274)
TAIL = (50.0, 42.0, 78.0)                # * the tail: half-width, bottom, top (on the back face's flat, z 40..80, at x -20)
EYES = (38.0, 7.0)                       # * the head's eye-spots: either side at the lens's height, radius (holes: the yellow shows)
BOSS_R, BOSS_L = 4.0, 4.0                # * bosses under the plates' screws; 4 long under the deck keeps 6.7 over the Pi box
TAP, PASS = 3.1, 3.5                     # the screw plate's tested M3 tap and pass (print-on-k2, 5)
PRO_SCREWS = [(x, s * 41.0) for x in (194.0, 251.0) for s in (1, -1)]                    # * clear of the vents
SEAM_SCREWS = [(48.0, 0.0), (176.0, 0.0)]                                                  # *
TAG_SCREWS = [(TAG_XC + a * 45.0 * math.cos(math.atan2(17.0, 156.0)), b * 45.0) for a in (1, -1) for b in (1, -1)]   # * its corners
DECK_SCREWS = PRO_SCREWS + SEAM_SCREWS + TAG_SCREWS


def deck_z(x):
    """the deck's top at x: the slope from the tail's chamfer up to the flat"""
    (x0, z0), x1 = BACK_TOP, FLAT_X
    return Z_TOP if x >= x1 else z0 + (Z_TOP - z0) * (x - x0) / (x1 - x0)


SLOPE = math.degrees(math.atan2(Z_TOP - BACK_TOP[1], FLAT_X - BACK_TOP[0]))
HEAD_SCREWS = [(s * 47.0, z) for z in (50.0, 104.0) for s in (1, -1)]                       # * (y, z), clear of the camera
TAIL_SCREWS = [(s * 41.0, z) for z in (49.0, 71.0) for s in (1, -1)]                       # *
VENTS = [(x, y) for x in (205.0, 215.0, 225.0, 235.0) for y in np.arange(-30.0, 31.0, 10.0)]  # diamonds, 10 apart, 7 across (the
VENT_H = 3.5                             # * a diamond's half-diagonal              # pack vent sim's windows, 11-22)
YELLOW, BLACK = '#f2b705', '#1d2124'
OUT = os.path.join(config.TWIN_OUT, 'print-mule-cover')


def inset(P, d):
    """a polygon (counter-clockwise) moved in by d, each corner mitred: its edges' lines moved in, then met"""
    P = np.asarray(P, float)
    n = len(P)
    L = []
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        t = (b - a) / np.linalg.norm(b - a)
        nrm = np.array([-t[1], t[0]])                    # left of the edge: inward for a counter-clockwise polygon
        L.append((a + d * nrm, t))
    out = []
    for i in range(n):
        (p0, t0), (p1, t1) = L[i - 1], L[i]
        A = np.array([t0, -t1]).T
        s = np.linalg.solve(A, p1 - p0)
        out.append(tuple(p0 + s[0] * t0))
    return out


def ccw(P):
    P = [tuple(p) for p in P]
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]))
    return P if a > 0 else P[::-1]


def section_poly(SECTION=None):
    """the whole cross-section in (y, z), carried on down past the rim (the rim is cut flat after)"""
    SECTION = SECTION or globals()['SECTION']
    (y4, z4), (y3, z3) = SECTION[-1], SECTION[-2]
    k = (y4 - y3) / (z4 - z3)
    low = (y4 + k * (-40.0 - z4), -40.0)
    right = SECTION[:-1] + [low]                       # the tuck carried on down, in line
    return ccw(right + [(-y, z) for y, z in reversed(right)])


def prisms(d=0.0, d_front=None, fenders=False):
    """the outside (d 0) or the inside (d the wall): the three prisms, each moved in by d, intersected. fenders: the 12-05 first draw"""
    S = ccw(section_poly(SECTION_FENDERS if fenders else None)); Pf = ccw(PROFILE); Pl = ccw(PLAN_FENDERS if fenders else PLAN)
    if d:
        S, Pf, Pl = inset(S, d), inset(Pf, d), inset(Pl, d)
    a = cq.Workplane('YZ', origin=(-100, 0, 0)).polyline(S).close().extrude(500)
    b = cq.Workplane('XZ', origin=(0, 0, 0)).polyline(Pf).close().extrude(300, both=True)
    c = cq.Workplane('XY', origin=(0, 0, -100)).polyline(Pl).close().extrude(400)
    W = a.intersect(b).intersect(c)
    if d_front:
        W = W.intersect(rect(-400, X_FRONT - d_front, -400, 400, -400, 400))
    return W


def outer():
    return prisms()


def inner():
    return prisms(T, T_FACE)


def deck_bosses():
    """(solid, holes) of the bosses under the deck plates' screws (vertical; the seam's lean 6 degrees): holes (x, y, d, z0, z1)"""
    B, H, holes = None, None, []
    for x, y in DECK_SCREWS:
        z1 = deck_z(x) - T / math.cos(math.radians(SLOPE if x < FLAT_X else 0)) - (BOSS_R * math.tan(math.radians(SLOPE)) if x < FLAT_X else 0)
        b = cq.Workplane('XY').add(cq.Solid.makeCylinder(BOSS_R, BOSS_L + 0.5, cq.Vector(x, y, z1 - BOSS_L), cq.Vector(0, 0, 1)))
        h = cq.Workplane('XY').add(cq.Solid.makeCylinder(TAP / 2, BOSS_L + T + 2.0, cq.Vector(x, y, z1 - BOSS_L + 0.6), cq.Vector(0, 0, 1)))
        B = b if B is None else B.union(b); H = h if H is None else H.union(h)
        holes.append((x, y, TAP, z1 - BOSS_L + 0.6, deck_z(x) - BOSS_R * math.tan(math.radians(SLOPE)) - 0.3 if x < FLAT_X else Z_TOP))
    return B, H, holes


def end_bosses(screws, x_wall, inward):
    """bosses on the inside of an end wall (x_wall its inner face; inward +1 or -1 along x), each a teardrop pointing up the way the
    shell prints (deck down, so up is -z): (solid, cut, holes along x as (y, z, x0, x1))"""
    B, H, holes = None, None, []
    for y, z in screws:
        x0, x1 = sorted((x_wall - inward * 0.5, x_wall + inward * BOSS_L))
        k = BOSS_R * MB.S45
        b = MB.xcyl(BOSS_R, x0, x1, y, z).union(MB.xprism([(y - k, z - k), (y, z - BOSS_R * math.sqrt(2)), (y + k, z - k)], x0, x1))
        hx0, hx1 = sorted((x_wall + inward * (BOSS_L - 0.6), x_wall - inward * 10.0))
        h = MB.xcyl(TAP / 2, hx0, hx1, y, z)
        B = b if B is None else B.union(b); H = h if H is None else H.union(h)
        holes.append((y, z, hx0, hx1))
    return B, H, holes


def camera_here():
    """his Waveshare IMX219 (from its listing), looking out of the front: lens front LENS_IN behind the front wall's face, cable edge up"""
    C = MB.camera(MB.EYE_Y)                               # its own: lens front at x -1 looking -x, in the eye at (25, 68), cable edge -y
    C = C.rotate((0, MB.EYE_Y, 0), (0, MB.EYE_Y, 1), 180)             # looks +x, lens front at x +1; cable edge now +y
    C = C.rotate((0, MB.EYE_Y, MB.EYE_Z), (1, MB.EYE_Y, MB.EYE_Z), 90)  # cable edge up
    return C.translate((X_FRONT - LENS_IN - 1.0, -MB.EYE_Y, CAM_Z - MB.EYE_Z))


def cam_holes_here():
    out = []
    for y, z in MB.cam_holes(MB.EYE_Y):
        dy, dz = -(y - MB.EYE_Y), z - MB.EYE_Z              # the half turn about z flips y
        out.append((-dz, CAM_Z + dy))                       # the quarter turn about +x
    return out


def cam_posts():
    x_wall = X_FRONT - T_FACE
    x_board = X_FRONT - LENS_IN - MB.CAM_LENS_UP            # the board's front face
    P, H = None, None
    r = MB.POST_D / 2
    for y, z in cam_holes_here():
        k = r * MB.S45
        p = MB.xcyl(r, x_board, x_wall + 0.5, y, z).union(MB.xprism([(y - k, z + k), (y, z + r * math.sqrt(2)), (y + k, z + k)], x_board, x_wall + 0.5))
        h = MB.xcyl(MB.TAP / 2, x_board - 1.0, x_board + MB.TAP_DEEP, y, z)
        P = p if P is None else P.union(p); H = h if H is None else H.union(h)
    return P, H


def eye_cut(extra=0.0):
    """the lens's throat through the front wall and its 120 degree funnel out through the head plate"""
    lens_x = X_FRONT - LENS_IN
    far = X_FRONT + PLATE_T + 1.0
    k = math.tan(math.radians(MB.FUNNEL))
    return MB.xcone(MB.THROAT, MB.THROAT + k * (far - lens_x), lens_x, far, 0.0, CAM_Z).union(
        MB.xcyl(MB.THROAT, X_FRONT - T_FACE - 1.0, lens_x + 0.01, 0.0, CAM_Z))


def base_pocket(c=0.3):
    """the lens module's 8.5 square base stands 1.2 into the front wall: a pocket for it, c round and past it (the check found it)"""
    x1 = X_FRONT - LENS_IN - MB.CAM_LENS_UP + MB.CAM_BASE_UP + c
    h = MB.CAM_BASE / 2 + c
    return rect(X_FRONT - T_FACE - 1.0, x1, -h, h, CAM_Z - h, CAM_Z + h)


def vents(z0, z1):
    V = None
    for x, y in VENTS:
        v = cq.Workplane('XY', origin=(0, 0, z0)).polyline([(x - VENT_H, y), (x, y + VENT_H), (x + VENT_H, y), (x, y - VENT_H)]).close().extrude(z1 - z0)
        V = v if V is None else V.union(v)
    return V


def clips():
    """the first body's clips on the floor's side edges (inner face at 72), each with a web out to the tuck"""
    C = None
    O = outer()
    for x in CLIPS:
        for s in (1, -1):
            c = MB.clip('+y' if s > 0 else '-y', x)
            web = rect(x - MB.CLIP_W / 2, x + MB.CLIP_W / 2, *sorted((s * 72.0, s * 84.0)), Z_RIM, 3.0).intersect(O)
            C = c.union(web) if C is None else C.union(c.union(web))
    return C


def side_holes(d=PASS, roof=False):
    """the side screws' holes, along y. roof: a pointed top, for the belly's lips (they print upright; the hole's flat top would sag)"""
    H = None
    for x in LIPS:
        for sg in (1, -1):
            h = cq.Workplane('XY').add(cq.Solid.makeCylinder(d / 2, 12.0, cq.Vector(x, sg * (Y_SIDE + 1.0), SIDE_Z), cq.Vector(0, -sg, 0)))
            if roof:
                r, k = d / 2, d / 2 * math.sqrt(0.5)
                h = h.union(cq.Workplane('XZ', origin=(0, sg * (Y_SIDE + 1.0), 0)).polyline(
                    [(x - k, SIDE_Z + k), (x, SIDE_Z + r * math.sqrt(2)), (x + k, SIDE_Z + k)]).close().extrude(sg * 12.0))
            H = h if H is None else H.union(h)
    return H


def back_trim(margin=0.5):
    """behind the floor, everything under the path a 21 mm step's edge takes round the back (kit) wheel as it climbs, backing up, with
    margin: the chin's foot and the side walls' back corners (12-06)"""
    ax, az, R = 20.0, 22.6, MU.R_W
    h = 21.0
    xe = ax - math.sqrt(R * R - (R - h) ** 2)                      # the first touch, x -11.25
    pts = [(x, az - math.sqrt(R * R - (ax - x) ** 2) + margin) for x in np.linspace(0.5, xe, 25)]
    P = [(0.5, -100.0)] + pts + [(-60.0, pts[-1][1]), (-60.0, -100.0)]
    return cq.Workplane('XZ').polyline(P).close().extrude(300, both=True)


def coupling_slots(r=SLOT_R):
    """a U through each side wall round the wheel's brass coupling (16 across, at the axle): round on top, open down to below the rim"""
    o, corners = MU.drive('B')
    W = None
    for c in corners:
        y0, y1 = sorted((c['s'] * 70.0, c['s'] * 95.0))
        u = rect(c['x'] - r, c['x'] + r, y0, y1, Z_RIM - 10.0, o['axle']).union(
            cq.Workplane('XY').add(cq.Solid.makeCylinder(r, y1 - y0, cq.Vector(c['x'], y0, o['axle']), cq.Vector(0, 1, 0))))
        W = u if W is None else W.union(u)
    return W


def shell(slot_r=SLOT_R, with_clips=False, bosses=True):
    """the yellow shell"""
    S = outer().cut(inner())
    S = S.cut(rect(-100, 400, -200, 200, -100, Z_RIM))                # the flat rim
    S = S.cut(back_trim())                                         # and the back's bottom edge follows the kit wheel's path
    S = S.cut(coupling_slots(slot_r))                               # 12-06: was BE.well_list(WELL_R), an arch round each tyre
    P, H = cam_posts()
    S = S.union(P).cut(H).cut(eye_cut()).cut(base_pocket())
    if bosses:
        B, Hd, _ = deck_bosses()
        Bf, Hf, _ = end_bosses(HEAD_SCREWS, X_FRONT - T_FACE, -1)
        Bt, Ht, _ = end_bosses(TAIL_SCREWS, X_BACK + T, 1)
        S = S.union(B).union(Bf).union(Bt).cut(Hd).cut(Hf).cut(Ht)
    S = S.cut(vents(Z_TOP - T - 1.0, Z_TOP + 1.0)).cut(side_holes())
    if with_clips:
        S = S.union(clips())
    return S


def belly_screws():
    """(x, y, kind): the belly's eight screws, up from under it"""
    return [(x, y, 'rear') for x, y in REAR_SCREWS] + [(x, y, 'front') for x, y in PS.FEET]


def belly(drop=NUT_DROP):
    """the second piece: a plate under the floor, drop under it (room for the nuts), pads up to the floor round its screws, lips up
    outside the floor's edges between the wheels for the side screws. Rounded corners; its bottom edges ramped so it slides over things"""
    z1 = -drop
    z0 = z1 - T_BELLY
    B = rect(BELLY_X[0], BELLY_X[1], -Y_SIDE, Y_SIDE, z0, z1).edges('|Z').fillet(R_PLATE).faces('<Z').edges().chamfer(1.5)
    for x, y, _ in belly_screws():
        B = B.union(cq.Workplane('XY').add(cq.Solid.makeCylinder(PAD_R, drop + 0.5, cq.Vector(x, y, z1 - 0.5), cq.Vector(0, 0, 1))))
    for x in LIPS:
        for sg in (1, -1):
            B = B.union(rect(x - LIP_W / 2, x + LIP_W / 2, *sorted((sg * LIP_Y[0], sg * LIP_Y[1])), z1 - 0.5, LIP_TOP)
                        .edges('|Y').fillet(3.0))
    for x, y, _ in belly_screws():
        B = B.cut(cq.Workplane('XY').add(cq.Solid.makeCylinder(PASS / 2, 20, cq.Vector(x, y, z0 + CB_DEEP + SKIN), cq.Vector(0, 0, 1))))
        B = B.cut(cq.Workplane('XY').add(cq.Solid.makeCylinder(CB_D / 2, CB_DEEP + 1, cq.Vector(x, y, z0 - 1), cq.Vector(0, 0, 1))))
    for x in LIPS:
        for sg in (1, -1):
            B = B.cut(rect(x - NUT_SLOT[2] / 2, x + NUT_SLOT[2] / 2, *sorted((sg * NUT_SLOT[0], sg * NUT_SLOT[1])), SIDE_Z - 3.175 - 0.3, LIP_TOP + 1))
    return B.cut(side_holes(roof=True))


def belly_hardware():
    """the screws, nuts and heads the belly brings, as solids: {name: Workplane}. Heads in their counterbores; the rear nuts on the
    floor's top; the side nuts in their slots; the side screws' heads on the shell's wall"""
    z0 = -NUT_DROP - T_BELLY
    def cyl_z(r, za, zb, x, y):
        return cq.Workplane('XY').add(cq.Solid.makeCylinder(r, zb - za, cq.Vector(x, y, za), cq.Vector(0, 0, 1)))
    out = {}
    W = None
    for x, y, kind in belly_screws():
        head = cyl_z(2.85, z0 + CB_DEEP - 1.65, z0 + CB_DEEP, x, y)
        L = 10.0 if kind == 'rear' else 14.0
        shank = cyl_z(1.4, z0 + CB_DEEP, z0 + CB_DEEP + L, x, y)
        w = head.union(shank)
        if kind == 'rear':
            w = w.union(cyl_z(3.15, FLOOR, FLOOR + 2.4, x, y))           # the nut on the floor's top
        W = w if W is None else W.union(w)
    out['belly screws'] = W
    W = None
    for x in LIPS:
        for sg in (1, -1):
            head = cq.Workplane('XY').add(cq.Solid.makeCylinder(2.85, 1.65, cq.Vector(x, sg * Y_SIDE, SIDE_Z), cq.Vector(0, sg, 0)))
            shank = cq.Workplane('XY').add(cq.Solid.makeCylinder(1.4, 6.0, cq.Vector(x, sg * Y_SIDE, SIDE_Z), cq.Vector(0, -sg, 0)))
            nut = cq.Workplane('XY').add(cq.Solid.makeCylinder(2.75, 2.4, cq.Vector(x, sg * (NUT_SLOT[0] + 0.1), SIDE_Z), cq.Vector(0, sg, 0)))
            w = head.union(shank).union(nut)
            W = w if W is None else W.union(w)
    out['side screws'] = W
    return out


def under_floor():
    """what hangs under the floor now: the bracket screws' nuts (2.4) with 1 of screw past them (his "maybe a mm at most"), and the
    shelf's feet's M3 heads (1.65; they become the belly's front screws)"""
    W = None
    import mule_floor as MFL
    for x, y in MFL.bracket_holes():
        w = cq.Workplane('XY').add(cq.Solid.makeCylinder(3.2, 2.4, cq.Vector(x, y, -2.4), cq.Vector(0, 0, 1))).union(
            cq.Workplane('XY').add(cq.Solid.makeCylinder(1.5, 1.0, cq.Vector(x, y, -3.4), cq.Vector(0, 0, 1))))
        W = w if W is None else W.union(w)
    return W


def soft(W, axis, face, r=R_PLATE):
    """a plate rounded: its outline's corners (edges along axis) by r, its outer face's edges by R_EDGE (prints back down)"""
    return W.edges('|' + axis).fillet(r).faces(face).edges().fillet(R_EDGE)


def plate_x(x_face, out, half, z0, z1):
    """an end plate on the face at x_face, standing out by PLATE_T (out +1 or -1), rounded"""
    x0, x1 = sorted((x_face, x_face + out * PLATE_T))
    return soft(rect(x0, x1, -half, half, z0, z1), 'X', '>X' if out > 0 else '<X')


def head():
    H = plate_x(X_FRONT, 1, *HEAD).cut(eye_cut())
    for s in (1, -1):
        H = H.cut(MB.xcyl(EYES[1], X_FRONT - 1, X_FRONT + PLATE_T + 1, s * EYES[0], CAM_Z))
    for y, z in HEAD_SCREWS:
        H = H.cut(MB.xcyl(PASS / 2, X_FRONT - 1, X_FRONT + PLATE_T + 1, y, z))
    return H


def tail():
    P = plate_x(X_BACK, -1, *TAIL)
    for y, z in TAIL_SCREWS:
        P = P.cut(MB.xcyl(PASS / 2, X_BACK - PLATE_T - 1, X_BACK + 1, y, z))
    return P


def pronotum():
    """the shield over the Pi box: its back corners rounder (a beetle's pronotum), vented"""
    x0, x1, hw = PRONOTUM
    P = rect(x0, x1, -hw, hw, Z_TOP, Z_TOP + PLATE_T)
    P = P.edges('|Z and <X').fillet(18.0).edges('|Z and >X').fillet(R_PLATE).faces('>Z').edges().fillet(R_EDGE)
    P = P.cut(vents(Z_TOP - 1.0, Z_TOP + PLATE_T + 1.0))
    for x, y in PRO_SCREWS:
        P = P.cut(cq.Workplane('XY').add(cq.Solid.makeCylinder(PASS / 2, PLATE_T + 2, cq.Vector(x, y, Z_TOP - 1), cq.Vector(0, 0, 1))))
    return P


def on_slope(W):
    """a solid drawn flat at the slope's foot (BACK_TOP), tipped up onto the slope"""
    xa, za = BACK_TOP
    return W.rotate((xa, 0, za), (xa, -1, za), SLOPE)


def along(x):
    """x on the slope, as its distance along the slope from the foot, plus the foot's x: where to draw it flat"""
    xa = BACK_TOP[0]
    return xa + (x - xa) / math.cos(math.radians(SLOPE))


def slope_holes(P, screws):
    for x, y in screws:
        P = P.cut(cq.Workplane('XY').add(cq.Solid.makeCylinder(PASS / 2, 20, cq.Vector(x, y, deck_z(x) - 5), cq.Vector(0, 0, 1))))
    return P


def seam():
    """the seam's two pieces, stadium ends, lying on the slope"""
    za = BACK_TOP[1]
    P = None
    for x0, x1 in SEAMS:
        p = rect(along(x0), along(x1), -SEAM_HW, SEAM_HW, za, za + PLATE_T).edges('|Z').fillet(SEAM_HW - 0.05).faces('>Z').edges().fillet(R_EDGE)
        P = p if P is None else P.union(p)
    return slope_holes(on_slope(P), SEAM_SCREWS)


def tag_cells():
    """the tag's white cells inside its black square as (s, y) centres on the drawn-flat plate, unmirrored seen from above (an
    image's columns run +x, its rows -y)"""
    sc = along(TAG_XC)
    return [(sc + (c - 3.5) * TAG_CELL, -(r - 3.5) * TAG_CELL) for r in range(8) for c in range(8) if TAG_BITS[r][c] == '1']


def tag_outline(z0, z1):
    sc = along(TAG_XC)
    return rect(sc - TAG_HALF, sc + TAG_HALF, -TAG_HALF, TAG_HALF, z0, z1).edges('|Z').fillet(R_PLATE)


def tag_plate():
    """the black plate: rounded in outline; its top stays flat for the white layer"""
    za = BACK_TOP[1]
    return slope_holes(on_slope(tag_outline(za, za + PLATE_T)), TAG_SCREWS)


def tag_white():
    """the white layer: everything outside the tag's black square, out to the plate's edge (a black frame round a thin white ring
    hid the tag from OpenCV's detector: it read the frame as a second square, 12-05), and the white cells inside it, each a hair over
    size so neighbours fuse"""
    z0 = BACK_TOP[1] + PLATE_T
    sc = along(TAG_XC)
    k = 4 * TAG_CELL
    W = tag_outline(z0 - 0.01, z0 + TAG_RAISE).cut(rect(sc - k, sc + k, -k, k, z0 - 1, z0 + 1))
    h = TAG_CELL / 2 + 0.005
    for sx, y in tag_cells():
        W = W.union(rect(sx - h, sx + h, y - h, y + h, z0 - 0.01, z0 + TAG_RAISE))
    W = slope_holes(on_slope(W.clean()), TAG_SCREWS)
    return W


def tag_image(px=1.0, mirror=False):
    """the tag as built, seen from straight above: 255 where the white layer is at the plate's top, a grey (yellow PLA) round it"""
    import cadquery as cq_
    W = tag_white().val()
    n = int(round(2 * (TAG_HALF + 10) / px))
    img = np.full((n, n), 200, np.uint8)
    for r in range(n):
        for c in range(n):
            x, y = TAG_XC - TAG_HALF - 10 + (c + 0.5) * px, TAG_HALF + 10 - (r + 0.5) * px
            if abs(x - TAG_XC) > TAG_HALF + 0.5 or abs(y) > TAG_HALF:
                continue
            z = deck_z(x) + PLATE_T / math.cos(math.radians(SLOPE)) + TAG_RAISE / 2
            img[r, c] = 255 if W.isInside(cq_.Vector(x, y, z), 0.01) else 20
    return img[:, ::-1] if mirror else img


def screw_heads():
    """M3 button heads (5.7 across, 1.65 tall), for the look and the clearance"""
    Hs = None
    def add(w):
        nonlocal Hs
        Hs = w if Hs is None else Hs.union(w)
    for x, y in DECK_SCREWS:
        if x >= FLAT_X:
            add(cq.Workplane('XY').add(cq.Solid.makeCylinder(2.85, 1.65, cq.Vector(x, y, Z_TOP + PLATE_T), cq.Vector(0, 0, 1))))
        else:                                                         # square to the seam, on its top
            n = cq.Vector(-math.sin(math.radians(SLOPE)), 0, math.cos(math.radians(SLOPE)))
            z = deck_z(x) + PLATE_T / math.cos(math.radians(SLOPE)) + (TAG_RAISE if (x, y) in TAG_SCREWS else 0.0)
            add(cq.Workplane('XY').add(cq.Solid.makeCylinder(2.85, 1.65, cq.Vector(x, y, z) - n * 0.3, n)))
    for y, z in HEAD_SCREWS:
        add(MB.xcyl(2.85, X_FRONT + PLATE_T, X_FRONT + PLATE_T + 1.65, y, z))
    for y, z in TAIL_SCREWS:
        add(MB.xcyl(2.85, X_BACK - PLATE_T - 1.65, X_BACK - PLATE_T, y, z))
    return Hs


def ribbon():
    """the camera's cable as it would run: up off the board's top edge, back over the Pi box to its top slot (the beetle's end)"""
    xb = X_FRONT - LENS_IN - MB.CAM_LENS_UP + 1.5
    return [[xb, 0.0, CAM_Z + 14.0], [xb - 1.0, 0.0, 117.5], [xb - 12.0, 0.0, 119.5], [230.0, 0.0, 119.0], [200.0, 0.0, 117.0],
            [196.0, 0.0, PS.PI_BOX[5]]]


STEP_LIMITS = {}


def check():
    bad = 0
    def ok(what, good, got=''):
        nonlocal bad
        bad += not good
        print(('PASS ' if good else 'FAIL ') + what + (': ' + got if got else ''), flush=True)
    S = shell()
    ok('the shell is one valid solid', len(S.solids().vals()) == 1 and S.val().isValid(), '%d solids' % len(S.solids().vals()))
    # the wall: points on the inside's faces, to the outside's surface
    import trimesh
    from scipy.spatial import cKDTree
    def thinnest(Ow, Iw):
        mo = trimesh.Trimesh(*BE.amesh(Ow, 0.05)); mi = trimesh.Trimesh(*BE.amesh(Iw, 0.05))
        dense = cKDTree(mo.sample(1500000, seed=2))
        P = mi.sample(20000, seed=1)
        P = P[P[:, 2] > Z_RIM + 3]
        return float(dense.query(P)[0].min())
    w = thinnest(outer(), inner())
    ok('the wall is 1.75 or more everywhere sampled', w >= 1.75, 'thinnest %.2f' % w)
    w0 = thinnest(outer(), prisms(0.8))
    ok('control: a 0.8 inside reads thin', w0 < 1.0, 'thinnest %.2f' % w0)
    iw = BE.in_wells(S, WELL_R)
    ok("4 or more from each tyre (the arches closed to coupling slots, 12-06)", all(g >= 4.0 for n, g in iw), str([round(g, 2) for n, g in iw]))
    M_ = MB.mule()
    vs = vol(shell(slot_r=7.0, bosses=False), M_['couplings'])
    ok('control: slots 14 across cut into the 16 couplings', vs > 1.0, '%.1f mm3' % vs)
    o_, cs_ = MU.drive('B')
    ins = sum(vol(S, rect(c['x'] - 25, c['x'] + 25, *sorted((c['s'] * 74.0, c['s'] * 80.0)), o_['axle'] + 11.0, o_['axle'] + 35.0)) for c in cs_)
    ok('the side walls are whole over each slot (the arches closed)', ins > 4 * 50 * 2 * 24 * 0.9, '%.0f mm3 of wall' % ins)
    ins0 = sum(vol(shell(bosses=False).cut(BE.well_list(WELL_R)[0]), rect(c['x'] - 25, c['x'] + 25, *sorted((c['s'] * 74.0, c['s'] * 80.0)), o_['axle'] + 11.0, o_['axle'] + 35.0)) for c in cs_)
    ok('control: the old arch cut back in at one wheel reads open', ins0 < ins - 1000, '%.0f mm3 of wall' % ins0)
    # room for bigger wheels or a track: nothing of the cover past 1 inside the wheels' inner faces, anywhere along or up
    room = lambda W_: sum(vol(W_, rect(-200, 400, *sorted((sg * (Y_WHEEL_IN - 1.0), sg * 300)), -50, 300)) for sg in (1, -1))
    plates_all = head().union(pronotum()).union(seam()).union(tag_plate()).union(tag_white()).union(tail()).union(screw_heads())
    v = room(S.union(plates_all))
    ok("nothing past 1 inside the wheels' inner faces (81.25): room for bigger wheels or a track", v < 0.001, '%.1f mm3' % v)
    v0 = room(prisms(fenders=True))
    ok("control: the first draw's fenders reach past it", v0 > 1000, '%.0f mm3' % v0)
    big = rect(-60, 310, *sorted((Y_WHEEL_IN, 140)), -11.15, 120.0)    # a 130 tall wheel or track band, the whole length, each side
    hit = sum(vol(S, big.mirror('XZ') if sg < 0 else big) for sg in (1, -1))
    ok('a band 130 tall (a bigger wheel, or a track) the whole length outside the inner faces touches nothing', hit < 0.001, '%.1f mm3' % hit)
    M = MB.mule()
    plates = dict(head=head(), pronotum=pronotum(), seam=seam(), tag=tag_plate(), tag_white=tag_white(), tail=tail(), screws=screw_heads())
    need = dict(floor=0.0, brackets=0.4, motors=0.4, shafts=0.4, heads=0.4, couplings=0.8, shelf=0.5)
    for k, part in M.items():
        if k == 'wheels':
            continue
        v = vol(S, part)
        g = MB.gap(S, part) if v < 0.001 else 0.0
        lim = need.get(k, 1.0)
        ok('it clears %s by %.1f' % (k, lim), v < 0.001 and g >= lim - 1e-6, 'gap %.2f, %.2f mm3' % (g, v))
    for k, p in plates.items():
        hit = [n for n, q in list(M.items()) + [('shell', S)] if vol(p, q) > 0.001]
        ok('the %s touches nothing' % k, not hit, str(hit))
    room = [n for n, b in MB.layout_boxes() if vol(S, rect(b[0] + 3, b[1] - 3, b[2] + 3, b[3] - 3, b[5], b[5] + 5.0)) > 0.001]
    pi = PS.PI_BOX
    room += ['pi slot'] if vol(S, rect(pi[0], pi[0] + 40.0, -30, 30, pi[5], pi[5] + 8.0)) > 0.001 else []
    ok("5 over every box's top, 8 over the Pi box's cable slot", not room, str(room))
    g = MB.gap(S, rect(pi[0], pi[1], pi[2], pi[3], pi[4], pi[5]))
    ok('the Pi box has 5 or more all round', g >= 5.0, 'gap %.2f' % g)
    cam = camera_here()
    ok('the camera sits clear behind the front wall', vol(S, cam) < 0.001 and all(vol(cam, p) < 0.001 for p in M.values()),
       'gap to the Pi box %.2f' % MB.gap(cam, rect(*pi)))
    cam0 = cam.translate((3.0, 0, 0))
    ok('control: 3 further forward it hits the wall', vol(S, cam0) > 0.001)
    # the camera's screws (12-09): placed by the holes they pass through, his board's corner holes (calipered). An M2 (r 1.0) from
    # behind the board, through its hole and into the post's tap, must touch no board; the posts touch the camera at its face only
    x_board = X_FRONT - LENS_IN - MB.CAM_LENS_UP
    def screws(holes):
        return [MB.xcyl(1.0, x_board - MB.CAM_T - 1.5, x_board + MB.TAP_DEEP, y, z) for y, z in holes]
    hit = [round(v, 2) for v in (vol(s, cam) for s in screws(cam_holes_here())) if v > 0.001]
    ok('each camera screw passes its board hole into its post', not hit, str(hit))
    old = [(-(z - MB.EYE_Z), CAM_Z - (y - MB.EYE_Y)) for y, z in MB.cam_holes_listing(MB.EYE_Y)]
    ok('control: the listing pattern (the posts before 12-09) puts the screws through the board',
       sum(vol(s, cam) > 0.001 for s in screws(old)) == 4)
    P, _ = cam_posts()
    ok('the posts touch the camera at its face only', vol(P, cam) < 0.001, '%.3f mm3' % vol(P, cam))
    # a step (12-06): the step's edge meets the wheel, then rides round it as the wheel climbs. A body point is hit if it stands past
    # the first touch and below the step's top, or between the touch and the axle and below the wheel's rim. Read off the mesh
    gz = -MU.OPTS['B']['belly']
    o, corners = MU.drive('B')
    xs = sorted({c['x'] for c in corners}); az = o['axle']
    def step_hit(W_, h, R=MU.R_W, end=1):
        V, _ = BE.amesh(W_, 0.1)
        g = az - R                                             # the ground under this wheel (the axle stays put in the floor's frame)
        ax = xs[1] if end > 0 else xs[0]
        d = end * (V[:, 0] - ax)
        reach = math.sqrt(R * R - (R - h) ** 2)
        below_top = V[:, 2] < g + h
        rim = az - np.sqrt(np.maximum(R * R - np.minimum(d, R) ** 2, 0))
        return int(((d >= reach) & below_top).sum() + ((d > 0) & (d < reach) & below_top & (V[:, 2] < rim - 0.05)).sum())
    def limit(W_, R, end):
        h = 2.0
        while h < R and not step_hit(W_, h + 0.5, R, end):
            h += 0.5
        return h
    def old_shell():                                           # the 12-05 ends: the back face straight down at x -12, both ends cut open below z 12
        global PROFILE
        keep = PROFILE; PROFILE = PROFILE_OLD
        try:
            W_ = outer().cut(inner()).cut(rect(-100, 400, -200, 200, -100, Z_RIM))
            return W_.cut(rect(-100, END_OPEN[0], -200, 200, -100, END_OPEN[2])).cut(rect(END_OPEN[1], 400, -200, 200, -100, END_OPEN[2]))
        finally:
            PROFILE = keep
    lim = {(n, e): limit(S, R, e) for n, R in (('kit', MU.R_W), ('100 mm', 50.0)) for e in (1, -1)}
    O = old_shell()
    lim0 = {e: limit(O, MU.R_W, e) for e in (1, -1)}
    ok('on the kit wheels the closed ends meet no lower step than the open ones did (the low corners of the side walls set both)',
       all(lim[('kit', e)] >= lim0[e] for e in (1, -1)),
       'forward %.1f (was %.1f), backing up %.1f (was %.1f)' % (lim[('kit', 1)], lim0[1], lim[('kit', -1)], lim0[-1]))
    ok('control: the old check (21 mm) read only the first touch: riding round the wheel, the old shell is hit',
       step_hit(O, 21.0, end=1) > 0 and step_hit(O, 21.0, end=-1) > 0)
    ok('on the 100 mm wheels a 30 mm step meets the wheels first, both ways', not step_hit(S, 30.0, 50.0, 1) and not step_hit(S, 30.0, 50.0, -1),
       'limits %.1f forward, %.1f back' % (lim[('100 mm', 1)], lim[('100 mm', -1)]))
    hang = rect(250.5, 262.0, -70, 70, -20.0, 0.0)
    ok('control: a skirt hung 20 under the floor at the front is hit on the 100 mm wheels', step_hit(hang, 30.0, 50.0, 1) > 0)
    chin = S.intersect(rect(-40, 0, -60, 60, -10, 30))
    ok('the back chin keeps out of the kit wheels path all the way round (a 21 mm step rides past it)', not step_hit(chin, 21.0, end=-1))
    wall = rect(-12.0, -10.0, -60, 60, Z_RIM, 40.0)
    ok('control: the old back face run straight down to the rim is hit', step_hit(wall, 21.0, end=-1) > 0)
    STEP_LIMITS.update({'%s %s' % (n, 'forward' if e > 0 else 'backing up'): v for (n, e), v in lim.items()})
    # the belly, the piece under the floor
    Bl = belly()
    HWb = belly_hardware()
    UF = under_floor()
    ok('the belly is one valid solid', len(Bl.solids().vals()) == 1 and Bl.val().isValid(), '%d solids' % len(Bl.solids().vals()))
    g = MB.gap(Bl, UF)
    ok('the belly clears the nuts and screw ends under the floor by 0.5 (they stand 3.4 down, his "maybe a mm" past the nut)', g >= 0.5, 'gap %.2f' % g)
    g0 = MB.gap(belly(drop=3.0), UF) if vol(belly(drop=3.0), UF) < 0.001 else 0.0
    ok('control: 3.0 of room under the floor hits them', g0 < 0.5, 'gap %.2f' % g0)
    for k, part in M.items():
        if k == 'floor':
            v = vol(Bl, part); ok("the belly's pads meet the floor's underside, nothing more", v < 0.001 and MB.gap(Bl, part) < 0.01, '%.2f mm3' % v)
            continue
        v = vol(Bl, part)
        g = MB.gap(Bl, part) if v < 0.001 else 0.0
        if g < 1.0:
            ok('the belly clears %s' % k, g >= 0.4, 'gap %.2f, %.2f mm3' % (g, v))
    hw_all = HWb['belly screws'].union(HWb['side screws'])
    hit = [k for k, p in list(M.items()) + [('under the floor', UF)] if k != 'floor' and vol(HWb['belly screws'], p) > 0.001]
    ok("the belly's screws and nuts hit nothing but the shelf's tapped feet", hit in ([], ['shelf']) and all(
        vol(HWb['belly screws'], p) < 0.001 for k, p in M.items() if k not in ('shelf', 'floor')), str(hit))
    hit = [k for k, p in list(M.items()) + [('belly', Bl), ('shell', S)] if vol(HWb['side screws'], p) > 0.05]
    ok('the side screws and their nuts sit in their holes and slots, touching nothing', not hit, str(hit))
    v = vol(Bl, S)
    g = MB.gap(Bl, S) if v < 0.001 else 0.0
    ok("the shell's rim sits on the belly (touching, not cutting)", v < 0.001 and g < 0.01, 'gap %.3f, %.2f mm3' % (g, v))
    lip_g = MB.gap(Bl.intersect(rect(LIPS[0] - 9, LIPS[0] + 9, 0, 80, -3.0, LIP_TOP + 1)), S)
    ok("the lips clear the shell's wall inside", lip_g >= 0.2, 'gap %.2f' % lip_g)
    gz = -MU.OPTS['B']['belly']
    lo_b, hi_b = BE.extent(Bl)
    ok('the belly keeps 5 off the ground (the floor kept %.2f)' % -gz, lo_b[2] - gz >= 5.0, '%.2f' % (lo_b[2] - gz))
    whole = dict(M); whole['belly'] = Bl; whole['under the floor'] = UF
    for dz in (120, 60, 30, 10, 3):
        hit = [k for k, p in whole.items() if vol(shell().translate((0, 0, dz)), p) > 0.001]
        if hit:
            break
    ok('with the side screws out, the shell lifts straight off, nothing in the way', not hit, str(hit))
    for dz in (60, 30, 10, 3):
        hit = [k for k, p in list(M.items()) + [('under the floor', UF)] if vol(Bl.translate((0, 0, -dz)), p) > 0.001]
        if hit:
            break
    ok('the belly goes on straight up from below, wheels and all in place', not hit, str(hit))
    v = sum(vol(Bl.union(HWb['side screws']), rect(-200, 400, *sorted((sg * (Y_WHEEL_IN - 1.0), sg * 300)), -50, 300)) for sg in (1, -1))
    ok('the belly and side screw heads stay inside the wheels too', v < 0.001, '%.2f mm3' % v)
    bh = [(x, y, PASS, -NUT_DROP + 0.2, -0.2) for x, y, _ in belly_screws()]
    bad_b = HW.walls(Bl, bh, "the belly's pads", mouth=0)
    rx = lambda W_: W_.rotate((0, 0, 0), (1, 0, 0), 90)                 # y -> z: a hole along y at (x, z) is one along z at (x, -z)
    sh = [(x, -SIDE_Z, PASS, sg * Y_SIDE - (1 if sg > 0 else 0) * T, sg * Y_SIDE + (0 if sg > 0 else 1) * T) for x in LIPS for sg in (1, -1)]
    sh = [(a, b, d, min(z0, z1), max(z0, z1)) for a, b, d, z0, z1 in sh]
    bad_s = HW.walls(rx(S), sh, "the shell's side holes", mouth=0)
    lh = [(x, -SIDE_Z, PASS, min(sg * NUT_SLOT[1], sg * LIP_Y[1]) + 0.05, max(sg * NUT_SLOT[1], sg * LIP_Y[1]) - 0.05) for x in LIPS for sg in (1, -1)]
    bad_l = HW.walls(rx(Bl), lh, "the lips' outer walls (the slot's own face aside)", mouth=0)
    ok('every belly and side hole keeps its wall', not bad_b and not bad_s and not bad_l)
    # every hole keeps its wall
    _, _, dh = deck_bosses()
    bad_d = HW.walls(S, dh, "the deck plates' bosses (vertical)", mouth=0)
    rot = S.rotate((0, 0, 0), (0, 1, 0), -90)                           # x -> z: a hole along x at (y, z) is one along z at (-z, y)
    eh = []
    for screws, xw, inw in ((HEAD_SCREWS, X_FRONT - T_FACE, -1), (TAIL_SCREWS, X_BACK + T, 1)):
        for y, z, x0, x1 in end_bosses(screws, xw, inw)[2]:
            eh.append((-z, y, TAP, max(x0, X_BACK), min(x1, X_FRONT)))
    xb = X_FRONT - LENS_IN - MB.CAM_LENS_UP                             # the camera's posts' M2 taps (12-09)
    eh += [(-z, y, MB.TAP, xb + 0.05, xb + MB.TAP_DEEP) for y, z in cam_holes_here()]
    bad_e = HW.walls(rot, eh, 'the head and tail bosses and the camera posts (along x)', mouth=0)
    ok('every boss hole keeps its wall', not bad_d and not bad_e)
    # the plates' own holes (12-11, L45: never checked; the shield's back pair had 0.6). Cosmetic plates: HW.WALL (1.0); load: HW.WALL_LOAD
    bad_p = HW.walls(pronotum(), [(x, y, PASS, Z_TOP, Z_TOP + PLATE_T) for x, y in PRO_SCREWS], "the shield's own holes (cosmetic, 1 mm)", mouth=0)
    rotp = lambda W_: W_.rotate((0, 0, 0), (0, 1, 0), -90)
    bad_p += HW.walls(rotp(tail()), [(-z, y, PASS, X_BACK - PLATE_T, X_BACK) for y, z in TAIL_SCREWS], "the tail plate's own holes (cosmetic, 1 mm)", mouth=0)
    bad_p += HW.walls(rotp(head()), [(-z, y, PASS, X_FRONT, X_FRONT + PLATE_T) for y, z in HEAD_SCREWS], "the head plate's own holes (cosmetic, 1 mm)", mouth=0)
    ok("every plate hole keeps its wall (L45: the shield's back pair don't; printed 12-11, fine unloaded, fix before a reprint)", not bad_p)
    slot = rect(PRO_SCREWS[0][0] - 1, PRO_SCREWS[0][0] + 1, PRO_SCREWS[0][1], PRO_SCREWS[0][1] + 10, Z_TOP - 10, Z_TOP + 1)
    ok('control: a slot cut into a boss breaks it', bool(HW.walls(S.cut(slot), dh[:1], 'control', mouth=0, quiet=True)))
    lo, hi = BE.extent(S)
    size = hi - lo
    ok("the shell fits the K2's 300 bed (with 4 to spare)", max(size[0], size[1]) <= 296, '%.0f x %.0f x %.0f' % tuple(size))
    lo, hi = BE.extent(Bl); size = hi - lo
    ok("the belly fits the bed", max(size[0], size[1]) <= 296, '%.0f x %.0f x %.0f' % tuple(size))
    return bad


def weight():
    import pickle
    parts = dict(shell=shell(), head=head(), pronotum=pronotum(), seam=seam(), tag=tag_plate(), tag_white=tag_white(), tail=tail())
    g = {k: p.val().Volume() * MB.M_PLA for k, p in parts.items()}
    sp = pickle.load(open(os.path.join(MU.OUT, 'mule_specs.pkl'), 'rb'))['B']
    gap_z = MU.OPTS['B']['belly']
    m = sum(g.values())
    c = sum(np.array(parts[k].val().Center().toTuple()) * g[k] for k in g) / m
    cs = np.array([c[0] - MU.CAP[0] / 2, c[1], c[2] + gap_z])
    M0, C0 = sp['mass'], np.asarray(sp['com'], float)
    C1 = (M0 * C0 + m * cs) / (M0 + m)
    lo, hi = BE.extent(parts['shell'])
    return dict(parts_g={k: round(v) for k, v in g.items()}, solid_g=m, mule_g=M0, mule_com=C0.tolist(), with_com=C1.tolist(),
                top=hi[2] + PLATE_T + gap_z, size=(hi - lo).tolist())


PRINTS = [   # the slices of 12-06 (tools/orca.py --draft, no brim; the shell with tree supports from the bed only): piece, colour, time, grams, note
    ('The shell', 'red', '11h 47m', 356, 'deck down; tree supports from the bed under the back\'s slope (6 degrees off flat, upside down), on its outside face'),
    ('The black plates: head, tail, shield, seam (two)', 'black', '1h 0m', 35, 'one plate, outer face up, no supports'),
    ('The tag', 'black, then white', '34m', 21, 'a pause at 3.0 mm to swap to white for the last five layers (three, 12-11, showed the black through)'),
]

CHECKS = ("<b>12-09, the camera posts on your board:</b> moved to its calipered corner holes; an M2 through each board hole runs into its post touching no board (the listing's pattern puts all four through the board: the control), the posts touch the camera at its face only, and each post's tap keeps its wall. "
          "<b>12-06, the ends closed by shape:</b> the back curves under along a kit wheel's path (1.5 inside it), so backing up a step rides round the wheel, never the shell: it meets a 34 mm step first. The step check now follows the edge round the wheel as it climbs; the old one read only the first touch, and by it the old open shell was hit too (the control). The front curves round the 100 mm wheel (his pick), 6 inside its tyre, down to the rim: on those wheels a 30 mm step meets the wheels first both ways; on the kit wheels a step over 7 mm meets the front first, as before (a skirt hung under the floor is hit: the control). It still lifts straight off. "
          "<b>12-06, the arches closed:</b> each wheel's arch (80 across) is now a slot round its brass coupling, 18 across and open down: 1.0 round each coupling, 4.25 from each tyre, the wall over it whole (the old arch cut back in reads open; slots 14 across cut the couplings: the controls), and the shell still lifts straight off. 59 of 60 pass; the one red is the superseded belly's lip holes. "
          "<b>12-06: the belly is gone.</b> The thick floor took its place; its own 28 checks (on its page) include the shell's rim on its "
          "ledge, its wall 0.3 clear, and the side screws in its lips' nuts. The 56 below ran on 12-05, with the belly. "
          "<b>All 56 pass</b>, each with a control that fails where one makes sense. The belly: one solid; 0.6 under the nuts and "
          "screw ends hanging under the floor (3.0 of room hits them); its pads meet the floor, nothing more; its screws hit nothing but "
          "the shelf's tapped feet; the side screws and nuts sit in their holes and slots; the shell's rim sits on it; its lips clear the "
          "shell's wall by 0.3; 5.15 off the ground; it goes on straight up from below and the shell lifts straight off it; it and the "
          "side heads stay inside the wheels; every hole keeps its wall. The rest: one valid solid; walls 2.0 wherever sampled; nothing past 1 inside the "
          "wheels' inner faces, so a band 130 tall the whole length outside them (a bigger wheel or a track) touches nothing (the fenders "
          "reached 960 cm3 into it); 7.4 from each tyre; it clears the floor, brackets, motors, shafts, couplings, the Pi shelf and every box, with 5 over every "
          "box's top, 6.4 round the Pi box and 8 over its cable slot; each plate sits on the shell and no plate or screw cuts into anything; the camera sits clear behind the "
          "front wall, 5.6 from the Pi box; a 21 mm step meets the wheels before the shell, forward and backing up (a 30 mm one hits it); "
          "it lifts straight off; every screw hole keeps its wall; the shell fits the K2's bed. On the way the check found the lens's base "
          "standing 1.2 into the front wall (pocketed), and the narrowed back corner 0.27 off the brackets' screw heads (moved back). The tag, rendered from the built white layer as seen from above, reads as AprilTag 36h11 #0 on the Pi's OpenCV "
          "detector, and its mirror image doesn't (the control); with a black frame round a thin white ring it didn't read at all, so the "
          "white now runs out to the plate's edge.")


def view():
    import json, base64
    S = shell()
    M = MB.mule()
    data = {}
    V, F = BE.amesh(S, 0.08, 0.12)
    data['shell'] = (base64.b64encode(V.astype('<f4').tobytes()).decode(), base64.b64encode(F.astype('<u4').tobytes()).decode())
    import mule_floor_thick as MFT                                   # 12-06: the thick floor replaces the floor and the belly
    hw = MFT.hardware()
    for k, p in dict(head=head(), pronotum=pronotum(), seam=seam(), tag=tag_plate(), tag_white=tag_white(), tail=tail(), screws=screw_heads(),
                      camera=camera_here(), belly=MFT.floor(), belly_hw=hw['bracket screws and nuts'],
                      side_hw=belly_hardware()['side screws'], under=hw['shelf screws']).items():
        data[k] = MB.mesh(p, 0.05)
    o_, cs_ = MU.drive('B')                                         # the 100 mm wheels (his pick), 27 wide, on the same axles and inner faces
    W100 = None
    for c in cs_:
        y0 = c['s'] * (c['y_wheel'] - MU.TW_W / 2) if c['s'] > 0 else c['s'] * (c['y_wheel'] + MU.TW_W / 2)
        w = cq.Workplane('XY').add(cq.Solid.makeCylinder(R_W100, MU.TW_W, cq.Vector(c['x'], y0, o_['axle']), cq.Vector(0, 1, 0)))
        W100 = w if W100 is None else W100.union(w)
    data['wheels100'] = MB.mesh(W100, 0.2)
    for k in ('brackets', 'motors', 'wheels', 'shafts', 'shelf', 'couplings'):
        data[k] = MB.mesh(M[k], 0.2)
    wt = weight()
    meta = dict(weight=wt, ribbon=ribbon(), belly=MU.OPTS['B']['belly'], checks=CHECKS, yellow=YELLOW, black=BLACK, prints=PRINTS)
    tpl = open(os.path.join(HERE, 'mule_cover_view_template.html'), encoding='utf-8').read()
    pub = os.path.join(OUT, 'view'); os.makedirs(pub, exist_ok=True)
    open(os.path.join(pub, 'index.html'), 'w', encoding='utf-8').write(tpl.replace('/*DATA*/', 'window.META=' + json.dumps(meta) + ';'))
    json.dump(dict(mesh=data, boxes=MB.box_meshes()), open(os.path.join(pub, 'mule_cover_mesh.json'), 'w'))
    print('wrote', pub, json.dumps(wt))
    return 0


def print_pieces():
    """every piece of the cover as it lies on the bed (2026-12-06): the shell deck down; the plates outer face up (the head and tail
    turned off their ends, the seam and the tag tipped back off the slope, so their holes lean the slope's angle as drawn). The tag is
    one piece: its black plate, then a filament swap to white for the last TAG_RAISE. {name: (Workplane, colour)}"""
    unslope = lambda W: W.rotate((BACK_TOP[0], 0, BACK_TOP[1]), (BACK_TOP[0], -1, BACK_TOP[1]), -SLOPE)
    out = {'shell': (shell().rotate((0, 0, 0), (1, 0, 0), 180), 'red'),
           'head': (head().rotate((0, 0, 0), (0, 1, 0), -90), 'black'),
           'tail': (tail().rotate((0, 0, 0), (0, 1, 0), 90), 'black'),
           'pronotum': (pronotum(), 'black'),
           'seam': (unslope(seam()), 'black'),
           'tag': (unslope(tag_plate().union(tag_white())), 'black, white from z %.1f' % PLATE_T)}
    placed = {}
    for k, (W, c) in out.items():
        bb = W.val().BoundingBox()
        placed[k] = (W.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin)), c)
    return placed


def export_cover():
    from export import write_stl, health
    os.makedirs(OUT, exist_ok=True)
    for k, (W, c) in print_pieces().items():
        p = os.path.join(OUT, 'cover_%s.stl' % k)
        write_stl(W.val().wrapped, p, lin=0.01, ang=0.1)
        good, msg = health(p)
        bb = W.val().BoundingBox()
        print('%-9s %-28s %5.0f x %5.0f x %5.1f  %s' % (k, c, bb.xlen, bb.ylen, bb.zlen, msg))
    return 0


def export():
    """the belly, print-oriented (its bottom on the bed, as drawn), with the mesh report. Superseded 12-06 by the thick floor"""
    from export import write_stl, health
    os.makedirs(OUT, exist_ok=True)
    B = belly()
    bb = B.val().BoundingBox()
    B = B.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))
    p = os.path.join(OUT, 'mule_belly.stl')
    write_stl(B.val().wrapped, p, lin=0.01, ang=0.2)
    good, msg = health(p)
    print(p, msg)
    return 0 if good else 1


if __name__ == '__main__':
    a = sys.argv[1:2]
    sys.exit(view() if a == ['view'] else export() if a == ['export'] else export_cover() if a == ['cover'] else check())
