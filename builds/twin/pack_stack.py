"""The pack box on the spring stack's joint, no walls, and a bench rig to kick it (2026-11-11, night).

Zach's calls this evening:
  - "no walls feels right to me too": the floor stays a plain pegged plate; nothing is fused to it or to a box below.
  - the pack: length 140 from his caliper (2026-11-14, "139 (140?)"); width and height from his model (LeftBattery.stl: 141 x 45.7 x 26, no leads drawn).
  - charging in place, later through a bought balance extension to "some kind of mount hole"; "for now i dont mind just unscrewing it
    to charge it". So no port yet: the balance plug's slot waits on his caliper.

The requirement (design-part step 1). The robot needs each pack held in the floor through drops and a hard kick, upright and upside
down, by its pegs and the lid alone, swappable by hand, its leads free to leave by an end. What would kill it: the pegs shear or
lift out in a kick, the pack rattles past the clip, a lead gets pinched. The bench test: build it on the rig, lid screwed, then the
walled bay's drops and kick. The hoop let a stack slide because nothing pegged it to anything fixed; this rig pegs it, and its
posts stand POST_GAP off the box, so they only catch a failure: if the box ends up against a post, the pegs didn't hold.

    python builds/twin/pack_stack.py           # builds, checks with controls, STLs in builds/twin/out/print/, builds/twin/out/pack_stack_view.html
    python builds/twin/pack_stack.py slice     # the same, and slices (draft, not sent)

Pieces:
  pack box   part_boxes.py's pack box (walls 2, both ends open for the lead, snap ridges; no side windows), its rim lowered so the clip has
             the ESC box's 3.0 of room, and the spring stack's pegs: two 4.6 on a diagonal, the rest 4.0, in 5.1 holes
  pack top   part_boxes.py's top, no pads: two TPU clips under it press the pack, two on it press the lid
  rig        a floor strip with the pack's 5.1 holes, four corner posts POST_GAP off the box, a lid on four M3 screws. Bench only

Frame: part_boxes.py's: x along the pack, y across, z up from the floor's underside. * = picked, for Zach to OK or measure.
"""
import base64, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import numpy as np
import cadquery as cq
import config
from export import write_stl, health
import peg_test as PT
from peg_test import rect, cyl, vol, FLOOR, mesh_of
import part_boxes as BX
from part_boxes import shift
import spring_stack as SS

PRINT = BX.PRINT
PACK = (140.0, 26.0, 45.7)       # on edge. Length: Zach's caliper 2026-11-14, "139 (140?)", drawn as 140 so either fits (139 -> 1.5 play, 140 -> 0.5);
                                 # was his model's 141, never calipered: the 11-14 box had about 3 mm of play (L25). Width, height: his model, fit on the bench
RIM = BX.BOTTOM + PACK[2] + SS.ROOM          # 50.7: the ESC box's 3.0 of room over the pack, for the clip
TOP_Z0 = FLOOR + RIM                          # the top's underside
LID_Z = TOP_Z0 + BX.LID_T + SS.ROOM           # the rig lid's underside: the same 3.0 over the top, so its clips squeeze 0.75
UNDER_X, OVER_X = (-45.0, 45.0), (-15.0, 15.0)   # * clips under the top (on the pack) and on it (under the lid), on the top's own holes
POST_GAP = 2.0        # * rig posts to the box: well over the pegs' 0.25, so only a failed peg lets the box reach one
POST_T, POST_LEG = 6.2, 12.0                  # * the walled bay's 5.8, thickened so the 3.1 tap hole keeps 1.55 of wall
LEAD_Y = 10.0         # the posts' legs across each end stop here (superseded 2026-11-14 at the lead corners: no end leg there)
# his pack's lead end (caliper, 2026-11-14): both leads leave at one corner, through notches open to the side face. Looking at the end with
# the main lead up, the notches are on the right, which puts them at +y at the +x end (and -y at -x, the pack turned round)
MAIN_NOTCH = (8.0, 5.0, 16.0)    # wide from the side face; top and bottom of the notch, down from the pack's top edge
BAL_NOTCH = (5.0, 5.0, 11.0)     # wide; bottom and top, up from the pack's bottom edge
LEAD_OUT = (10.0, 5.0)           # straight run before each bends, main and balance (his "maybe")
BAL_PLUG = (25.0, 9.0, 12.0)     # the balance plug, long x wide x tall: for the charge port later
SLOT_W = MAIN_NOTCH[0] + 1.0     # * the corner slot, in from the pack's side face: the wider notch + 1
SLOT_Z0 = 2.0                    # * the slot's floor over the box's bottom: the balance notch starts 5 up
PILOT, CLEAR = 3.1, 3.5                       # M3 tap and pass, read off the screw plate by Zach 2026-11-11 (vertical holes, PLA)
SCREW_L, LID_T = 12.0, 3.0                    # his M3 x 12; the walled bay's lid
PILOT_DEEP = 11.0
RIG_FLOOR = FLOOR                             # the patch's 2.6, so the pegs sit as they will in the robot's floor
RIG_R = 6.0           # * the strip's corners rounded: a square corner of the 2.6 patch broke in the bay's drops
LID_R = 3.0           # * the rig lid's corners: R6 left 0.15 of plastic between each screw hole and the edge, and they broke (11-14, K49)

A_, B_ = PACK[0] + 2 * BX.FIT, PACK[1] + 2 * BX.FIT
OX, OY = A_ / 2 + BX.T_W, B_ / 2 + BX.T_W      # the box's outside, half: 72.75, 15.25
IX, IY = OX + POST_GAP, OY + POST_GAP           # the posts' inner faces


def slot_y(s):
    """the corner slot across: from SLOT_W in from the pack's side face to 0.5 into the side wall (a cut overruns the face it meets)"""
    return tuple(sorted((s * (PACK[1] / 2 - SLOT_W), s * (B_ / 2 + 0.5))))


def pack_box(old=False):
    """part_boxes.pack_box with the lower rim and the spring stack's pegs. Lead ways out: a slot at one corner of each end, on opposite
    sides, open at the top and down to 2 over the bottom, so the pack goes in either end first with its main lead up. old: the centred
    18 mm window it had to 2026-11-14 (the control: it covered the balance lead and half the main one)"""
    cuts = []      # no side windows: printed mouth down (as the ESC boxes were), their tops would be 54 mm bridges
    for s in (-1, 1):
        xs = sorted((s * (A_ / 2 - 0.5), s * (A_ / 2 + BX.T_W + 1)))
        cuts.append((*xs, -9.0, 9.0, FLOOR + BX.BOTTOM + 10.0, FLOOR + RIM + 1) if old else (*xs, *slot_y(s), FLOOR + BX.BOTTOM + SLOT_Z0, FLOOR + RIM + 1))
    top = FLOOR + BX.BOTTOM + PACK[2]
    rid = [('y', s, c, 20.0, top + 0.15) for s in (-1, 1) for c in (-35.0, 35.0)]
    return SS.with_pegs(BX.box(A_, B_, RIM, (), cuts, rid), BX.PACK_PEGS)


def pack_top():
    return BX.top_piece(A_, B_, RIM, BX.grid(np.arange(-60.0, 61.0, 15.0)), pads=())


def pack_solid():
    return rect(-PACK[0] / 2, PACK[0] / 2, -PACK[1] / 2, PACK[1] / 2, FLOOR + BX.BOTTOM, FLOOR + BX.BOTTOM + PACK[2])


def clip_at(x, z, up):
    c = SS.clip(SS.BLADE)
    if not up:
        c = c.rotate((0, 0, 0), (0, 1, 0), 180)
    return shift(c, x, 0.0, z)


def clips_under():
    return [clip_at(x, TOP_Z0, False) for x in UNDER_X]


def clips_over():
    return [clip_at(x, TOP_Z0 + BX.LID_T, True) for x in OVER_X]


def union(ws):
    F = None
    for w in ws:
        F = w if F is None else F.union(w)
    return F


def pilot_xy():
    return [(sx * (IX + POST_T / 2), sy * (IY + POST_T / 2)) for sx in (-1, 1) for sy in (-1, 1)]


def posts(old=False):
    F = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            xi, yi = sx * IX, sy * IY
            xo, yo = xi + sx * POST_T, yi + sy * POST_T
            F.append(rect(*sorted((xi - sx * POST_LEG, xo)), *sorted((yi, yo)), RIG_FLOOR - 0.5, LID_Z))
            if sx != sy or old:                                       # no end leg at a lead corner (+x +y, -x -y): the lead runs straight out there
                F.append(rect(*sorted((xi, xo)), *sorted((sy * LEAD_Y, yo)), RIG_FLOOR - 0.5, LID_Z))
    P = union(F)
    for x, y in pilot_xy():
        P = P.cut(cyl(PILOT, LID_Z - PILOT_DEEP, LID_Z + 1.0, x, y))
    return P


def rig_floor():
    hx, hy = IX + POST_T, IY + POST_T
    F = rect(-hx, hx, -hy, hy, 0.0, RIG_FLOOR).edges('|Z').fillet(RIG_R)
    for x, y in BX.PACK_PEGS:
        F = BX.through(F, x, y, 0.0, RIG_FLOOR)
    return F.union(posts())


def lid():
    hx, hy = IX + POST_T, IY + POST_T
    F = rect(-hx, hx, -hy, hy, LID_Z, LID_Z + LID_T).edges('|Z').fillet(LID_R)
    for x, y in pilot_xy():
        F = F.cut(cyl(CLEAR, LID_Z - 1.0, LID_Z + LID_T + 1.0, x, y))
    return F


def screws():
    return union(cyl(2.9, LID_Z + LID_T - SCREW_L, LID_Z + LID_T, x, y).union(cyl(5.7, LID_Z + LID_T, LID_Z + LID_T + 1.65, x, y)) for x, y in pilot_xy())


def build():
    return dict(rig=rig_floor(), box=pack_box(), pack=pack_solid(), under=union(clips_under()), top=pack_top(), over=union(clips_over()), lid=lid(), screws=screws())


def check(A):
    ok = True

    def line(what, good, got=''):
        nonlocal ok
        ok &= bool(good)
        print('  %-78s %s %s' % (what, got, 'ok' if good else 'FAIL'))
    print('--- seated')
    for a, b in (('rig', 'box'), ('box', 'pack'), ('box', 'top'), ('top', 'pack'), ('rig', 'pack'), ('lid', 'top'), ('lid', 'box'), ('box', 'under')):
        v = vol(A[a], A[b]); line('the %s clears the %s' % (a, b), v < 1e-3, '%.3f mm3' % v)
    for k, z0, z1 in (('under', TOP_Z0, TOP_Z0 + 3.0), ('over', TOP_Z0, TOP_Z0 + BX.LID_T)):      # the prongs: in the top's holes
        prongs = A[k].intersect(rect(-80, 80, -20, 20, z0, z1))
        body = A[k].cut(rect(-80, 80, -20, 20, z0, z1))
        v = vol(A['top'], body); line('the %s clips\' bodies clear the top' % k, v < 1e-3, '%.3f mm3' % v)
        v = vol(A['top'], prongs); line('their prongs\' corners press in the 5.1 holes, as the TPU clips do (by design)', 0.5 < v < 4.0, '%.2f mm3' % v)
    v = vol(A['box'], rect(-PACK[0] / 2 - 0.3, PACK[0] / 2 + 0.3, -PACK[1] / 2 - 0.3, PACK[1] / 2 + 0.3, FLOOR + BX.BOTTOM + 1, FLOOR + 40)); line('control: a pack 0.3 bigger each side hits the box', v > 1, '%.1f mm3' % v)
    v = vol(A['rig'], shift(A['box'], x=7.5)); line('control: the box half a pitch off its holes hits the floor', v > 1, '%.1f mm3' % v)
    print('--- the clips press')
    v = vol(A['under'], A['pack']); line('the under clips press the pack', v > 0.5, '%.2f mm3' % v)
    v = vol(A['under'], shift(A['pack'], z=-SS.SQUEEZE - 0.01)); line('control: a pack %.2f lower is only touched' % SS.SQUEEZE, v < 1e-3, '%.3f mm3' % v)
    v = vol(A['over'], A['lid']); line('the over clips press the lid', v > 0.5, '%.2f mm3' % v)
    v = vol(A['over'], shift(A['lid'], z=SS.SQUEEZE + 0.01)); line('control: the lid %.2f higher is only touched' % SS.SQUEEZE, v < 1e-3, '%.3f mm3' % v)
    print('--- no walls: only the pegs stop it sideways')
    room = (BX.HOLE - SS.LOC) / 2
    for d, axis in ((POST_GAP - 0.1, 'x'), (POST_GAP - 0.1, 'y')):
        v = vol(posts(), shift(A['box'], **{axis: d})); line('the box %.1f along %s still clears the posts' % (d, axis), v < 1e-3, '%.3f mm3' % v)
    v = vol(posts(), shift(A['box'], x=POST_GAP + 0.1)); line('control: %.1f along x meets a post' % (POST_GAP + 0.1), v > 1e-3, '%.3f mm3' % v)
    line('the pegs stop it %.2f in, %.1fx short of a post' % (room, POST_GAP / room), room * 4 < POST_GAP)
    print('--- how it goes in, from above, in order')
    for k in ('box', 'pack', 'under', 'top', 'over'):
        hit = max(vol(posts(), shift(A[k], z=dz)) for dz in (5.0, 30.0, 60.0, 120.0))
        line('the %s comes down between the posts' % k, hit < 1e-3, '%.3f mm3' % hit)
    print('--- the leads leave at the corner, by either end (his notches, 2026-11-14)')
    pb = FLOOR + BX.BOTTOM; pt = pb + PACK[2]

    def leads(s):
        """each lead's notch, carried straight out past its bend and the posts: main, then balance"""
        x = sorted((s * (A_ / 2 - 1.0), s * (OX + POST_GAP + POST_T + LEAD_OUT[0] + 5.0)))
        return (rect(*x, *sorted((s * (PACK[1] / 2 - MAIN_NOTCH[0]), s * PACK[1] / 2)), pt - MAIN_NOTCH[2], pt - MAIN_NOTCH[1]),
                rect(*x, *sorted((s * (PACK[1] / 2 - BAL_NOTCH[0]), s * PACK[1] / 2)), pb + BAL_NOTCH[1], pb + BAL_NOTCH[2]))
    for s in (-1, 1):
        for n, r in zip(('main', 'balance'), leads(s)):
            v = vol(A['rig'], r) + vol(A['box'], r); line('open: the %s lead at the %s end, straight out past the posts' % (n, '+x' if s > 0 else '-x'), v < 1e-3, '%.3f mm3' % v)
    O = pack_box(old=True)
    v = vol(O, leads(1)[1]); line('control: the old centred window covers the balance lead', v > 1, '%.1f mm3' % v)
    v = vol(O, leads(1)[0]); line('control: and part of the main lead', v > 1, '%.1f mm3' % v)
    v = vol(posts(old=True), leads(1)[0]); line('control: the old end leg of a post stands in the main lead', v > 1, '%.1f mm3' % v)
    v = vol(A['box'], rect(-OX - 1, -A_ / 2 + 0.5, -PACK[1] / 2 + 0.5, PACK[1] / 2 - SLOT_W - 0.5, pb + 1.0, pt - 1.0)); line('the -x end wall still stands across %.1f of the pack' % (PACK[1] - SLOT_W - 1.0), v > 50, '%.0f mm3' % v)
    v = vol(A['box'], shift(A['pack'], x=0.3)); line('so the pack 0.3 along x meets an end wall', v > 1e-3, '%.2f mm3' % v)
    print('--- the screws (tap %.1f, pass %.1f: the screw plate)' % (PILOT, CLEAR))
    v = vol(A['screws'], A['lid']); line('each goes through the lid', v < 1e-3, '%.3f mm3' % v)
    # a printed hole comes out under its drawn size, so a 3.1 hole holds an M3 (the screw plate): the check is that plastic surrounds
    # each hole all the way round for the screw's depth, not that the drawn solids overlap
    z0 = LID_Z + LID_T - SCREW_L
    for x, y in pilot_xy():
        ring = cyl(PILOT + 2.4, z0, LID_Z, x, y).cut(cyl(PILOT, z0 - 1, LID_Z + 1, x, y))
        full = float(ring.val().Volume()); got = vol(ring, A['rig'])
        line('plastic all round the tap hole at (%.0f, %.0f), %.1f deep' % (x, y, LID_Z - z0), got > 0.99 * full, '%.0f of %.0f mm3' % (got, full))
    ring = cyl(PILOT + 2.4, z0, LID_Z, pilot_xy()[0][0] + 2.5, pilot_xy()[0][1]).cut(cyl(PILOT, z0 - 1, LID_Z + 1, pilot_xy()[0][0] + 2.5, pilot_xy()[0][1]))
    v = vol(ring, A['rig']); line('control: a hole 2.5 off, at the post\'s edge, is not surrounded', v < 0.99 * float(ring.val().Volume()), '%.0f mm3' % v)
    line('thread in the post %.1f, the pilot %.1f deep' % (SCREW_L - LID_T, PILOT_DEEP), SCREW_L - LID_T < PILOT_DEEP)
    w = POST_T / 2 - PILOT / 2; line('wall round each pilot %.2f (his eye passed about 1.4)' % w, w >= 1.4)
    for k in ('box', 'pack', 'top', 'over'):
        v = vol(A['screws'], A[k]); line('the screws clear the %s' % k, v < 1e-3, '%.3f mm3' % v)
    b = A['rig'].val().BoundingBox()
    print('Rig %.1f x %.1f, posts to %.1f; box %.1f x %.1f x %.1f' % (b.xlen, b.ylen, LID_Z, 2 * OX, 2 * OY, RIM))
    return ok


def printed(A):
    flip = lambda w: w.rotate((0, 0, 0), (1, 0, 0), 180)
    return dict(pack_box=flip(A['box']), pack_top=flip(A['top']), pack_rig=A['rig'], pack_rig_lid=flip(A['lid']))   # box mouth down, as the ESC boxes


def export(A):
    good, paths = True, {}
    for k, w in printed(A).items():
        w = w.translate((0, 0, -w.val().BoundingBox().zmin))
        p = os.path.join(PRINT, '%s.stl' % k)
        write_stl(w.val().wrapped, p, lin=0.02, ang=0.2)
        h_ok, msg = health(p); good &= bool(h_ok)
        b = w.val().BoundingBox()
        print('  %-13s %6.1f x %5.1f x %5.1f  %s %s' % (k, b.xlen, b.ylen, b.zlen, 'ok ' if h_ok else 'BAD', msg))
        paths[k] = p
    return good, paths


# the grip settings for long flat footprints (L24, 2026-11-14; was bed 50, brim 5, 220 C at 60 mm/s, fan from layer 2)
GRIP = [x for k in ('textured_plate_temp=60', 'textured_plate_temp_initial_layer=60', 'brim_width=8', 'nozzle_temperature_initial_layer=225',
                    'initial_layer_speed=35', 'close_fan_the_first_x_layers=3') for x in ('--set', k)]


def slice_all(paths):
    out = {}
    for name, keys in (('pack_parts', ('pack_box', 'pack_top')), ('pack_rig', ('pack_rig', 'pack_rig_lid'))):
        r = subprocess.run([sys.executable, os.path.join(config.REPO, 'tools', 'orca.py'), *[paths[k] for k in keys], '--draft', '--set', 'enable_support=0',
                            '--set', 'brim_type=outer_only', *GRIP, '--name', name + '_grip', '--out', os.path.join(config.TWIN_OUT, 'grid', 'gcode')],
                           capture_output=True, text=True)
        print(r.stdout.strip() or r.stderr[-800:])
        m = re.search(r'^\s+(.+?), ([\d.]+) g,', r.stdout, re.M)
        out[name] = dict(time=m.group(1).strip(), g=float(m.group(2))) if m else dict(time='', g=0.0)
    return out


def page(A, info):
    COL = dict(rig=0xb9c4d0, box=0xe0b35c, pack=0x4a78b5, under=0xd9604a, top=0x5fb3a1, over=0xd9604a, lid=0x8f8fd6, screws=0x7a838c)
    NAME = dict(rig='Test floor + posts (rig)', box='Pack box', pack='Your pack', under='2 TPU clips on the pack', top='Pack top', over='2 TPU clips under the lid',
                lid='Rig lid', screws='4 x M3 x 12')
    parts = []
    for i, k in enumerate(('rig', 'box', 'pack', 'under', 'top', 'over', 'lid', 'screws')):
        V, F = mesh_of(A[k], 0.05)
        parts.append(dict(k=k, name=NAME[k], color=COL[k], step=i, v=base64.b64encode(V.tobytes()).decode(), f=base64.b64encode(F.tobytes()).decode()))
    meta = dict(info=info, gap=POST_GAP, room=(BX.HOLE - SS.LOC) / 2, lid_z=LID_Z, rim=RIM)
    html = open(os.path.join(HERE, 'pack_stack_view_template.html'), encoding='utf-8').read().replace('/*DATA*/', 'window.PARTS=' + json.dumps(parts) + ';window.META=' + json.dumps(meta) + ';')
    p = os.path.join(config.TWIN_OUT, 'pack_stack_view.html')
    open(p, 'w', encoding='utf-8').write(html)
    print('wrote %s (%.1f MB)' % (p, len(html) / 1e6))


if __name__ == '__main__':
    A = build()
    good = check(A)
    g2, paths = export(A); good &= g2
    info = slice_all(paths) if 'slice' in sys.argv[1:] else {}
    if os.path.exists(os.path.join(HERE, 'pack_stack_view_template.html')):
        page(A, info)
    print('checks:', 'all pass' if good else 'SOMETHING FAILED')
    sys.exit(0 if good else 1)
