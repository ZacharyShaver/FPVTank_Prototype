"""The ESC box screwed down through its own peg spots, nuts under the floor (2026-11-22). Two of them, one per ESC.

Zach, 2026-11-22: "just start getting all the boxes printed for the parts we have today ... The design of the box for the batteries
has probably told us enough about how we need to accomplish this." Then, after heat-set inserts failed the insert plate: nuts stay.

What carries over, unchanged, from the boxes on the bench:
  inside     part_boxes' ESC opening, 45.0 x 24.5, with its lead window and snap ridges: 11-10, "both ESCs go into both boxes",
             no force, 0.1-0.3 of wiggle
  hold-down  a TPU clip hung from the top's two middle holes, in 3.0 of room over the ESC: the spring stack, 11-11 ("quite solid
             when assembled", about 5 drops)
  screws     the pack box's: an M3 x 8 dropped in from inside (ESC out) through a head pocket in the box floor and the floor's
             5.1 hole into a nut under it. 11-15: "wont budge"
  top        screwed to the box by four M3 x 12 into 3.1 pilots, as the pack box's top
What changes: the box floor goes 2.0 -> 3.7 for the head pockets, so everything above rides 1.7 higher; the pegs at the four
corner spots become screws, the two middle ones stay as the 4.6 locating pegs; the top's corner screws go into blocks on the box's
ends, not its sides, so the finned face and its lead window stay clear and the box stays 28.5 wide. No skins (his call 11-15):
the pockets print on supports, as the tall pack box.

The requirement. The ESC stays put through drops and a kick, upright and upside down, under its top; its leads leave by the window
in the finned face; it swaps by taking the top off. What would kill it: a nut pulls into the floor's 5.1 hole; the top's screws
strip their pilots; a lead is pinched by the top or a post.

    python builds/twin/esc_through.py [slice]

Frame: part_boxes.py's. x along the ESC, y across (+y the finned face and the window), z up from the floor's underside. * = picked.
"""
import base64, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import numpy as np
import cadquery as cq
import config
from export import write_stl, health
from peg_test import rect, cyl, vol, FLOOR, PITCH, mesh_of
import part_boxes as BX
import spring_stack as SS
import pack_corners as PC
import pack_stack as PS
import pack_through as T
import hole_walls as HW
import modular_floor as MF
import overhangs as OH

ESC = BX.ESC                                  # (45.0, 24.0, 34.0): his caliper, long, thick, tall, on edge
A_, B_ = BX.ESC_A, BX.ESC_B                   # 45.0 x 24.5: the tested opening
OX, OY = A_ / 2 + BX.T_W, B_ / 2 + BX.T_W     # 24.5, 14.25
LIP, CB_D, CB_DEEP = T.LIP, T.CB_D, T.CB_DEEP # the pack box's head pocket: 1.8 under the head, 6.4 across, 1.9 deep
BOT = LIP + CB_DEEP                           # 3.7
ROOM = SS.ROOM                                # 3.0 over the ESC for the clip, as the spring stack
RIM = BOT + ESC[2] + ROOM                     # 40.7 (the 11-10 box: 39.0)
TOP_Z0 = FLOOR + RIM
ESC_Z0 = FLOOR + BOT
SITES = sorted(BX.ESC_PEGS)                   # the six peg spots: x -15, 0, 15 on the two rows
SCREWS = [(x, y) for x in (-15.0, 15.0) for y in (-7.5, 7.5)]   # * the four corner spots, as the pack box's four end spots
PEGS = [s for s in SITES if s not in SCREWS]  # (0, -7.5), (0, 7.5): both locate (4.6)
FLOOR_L = T.FLOOR_L                           # M3 x 8: 1.8 + 2.6 + the nut, 1.2 past it
TOP_CB = 1.9                                  # * the top's head pockets (Zach 2026-11-22: "Head pockets"): 6.4 across, the head 0.25 under the top's face
TOP_SCREW = 10.0                              # his M3 x 10: sunk 1.9, an M3 x 12 would reach 10.9 into the 11.0 pilot; the 10 leaves 8.9 of thread (tested 9.0)
PX = A_ / 2 + PC.PILOT / 2 + 1.4 + 0.05      # 25.5: the pilot as close to the ESC as its 1.4 of wall allows
END_X = PX + CB_D / 2 + 1.0 + 0.05           # 29.75: the box's ends, so the top's 6.4 pocket keeps 1.0 of wall to the end
PY = OY - CB_D / 2 - 1.0 - 0.05              # 10.0: the same off the long walls (with a plain hole it was 11.15)
POST = END_X - A_ / 2                         # 7.25: an end block's depth (6.2 before the pockets)
WIN = BX.ESC_WIN                              # (-18, 18) along x; from 12 over the ESC's bottom up through the rim
WIN_Z0 = ESC_Z0 + 12.0
CLIP_BODY, CLIP_FREE = 2.1, 3.0               # his caliper of today's clips (11-20); drawn 2.25 and 3.75


def end_blocks(z0, z1):
    """a block across each end, A_/2 .. END_X, the full width, its outer corners rounded 1.0 (a bigger round eats the pilot's wall)"""
    F = None
    for s in (-1, 1):
        b = rect(*sorted((s * (A_ / 2 + 0.5), s * END_X)), -OY, OY, z0, z1).edges('|Z and %sX' % ('>' if s > 0 else '<')).fillet(1.0)
        F = b if F is None else F.union(b)
    return F


def corners():
    return [(sx * PX, sy * PY) for sx in (-1, 1) for sy in (-1, 1)]


# ---------------------------------------------------------------- heat vents (Zach 2026-11-22: "heat vents should be going on the parts please";
# "we should have a good idea from our simulations what a decent heat vent is going to be like")
# The vented pack box's windows, as its sim settled them (pack_vent.py, 2026-11-20): diamonds corner up, every edge at 45 degrees so the
# walls print without supports either way up, staggered on a 10 pitch, 7 across (struts 2.1), 2.5 clear of the box floor and the corners,
# 3 under the rim's lead-in. On the 300 g pack, every window open cost 49 -> 41 g; up to 75 % the lead slot, not the windows, set the limit.
# The ESC weighs a fraction of the pack, so here every site that fits is open. Not re-solved for this box.
VP, VD = 10.0, 7.0                                       # pack_vent.P, pack_vent.DIA
V_LO = FLOOR + BOT + 2.5                                  # 8.8
V_HI = FLOOR + RIM - BX.LEAD - 3.0                       # 39.7
V_EDGE = 2.5


def diamond(normal, u, z, t0, t1, d=VD):
    """a diamond window centred at (u along the wall, z), cut from t0 to t1 through it; normal 'y' for the long walls, 'x' for the ends"""
    h = d / 2
    pts = [(u - h, z), (u, z - h), (u + h, z), (u, z + h)]
    if normal == 'y':
        P, v = [cq.Vector(a, t0, b) for a, b in pts], cq.Vector(0, t1 - t0, 0)
    else:
        P, v = [cq.Vector(t0, a, b) for a, b in pts], cq.Vector(t1 - t0, 0, 0)
    return BX.W(cq.Solid.extrudeLinear(cq.Wire.makePolygon(P + [P[0]]), [], v))


def lattice(u_half, z_lo, z_hi):
    """the staggered sites on a wall face u_half each side of its middle, between z_lo and z_hi"""
    out, h = [], VD / 2
    for row in range(40):
        z = z_lo + h + row * VP / 2
        if z + h > z_hi:
            break
        off = 0.0 if row % 2 == 0 else VP / 2
        for i in range(-6, 7):
            u = i * VP + off
            if abs(u) + h <= u_half:
                out.append((u, z))
    return out


PILOT_Z0 = FLOOR + RIM - PC.PILOT_DEEP                    # the end blocks' pilots run from here up
PILOT_KEEP = PC.PILOT / 2 + 1.4 + 0.3                     # a window stays this far off a pilot's axis in y, where they share height


def vent_sites():
    """(normal, side, u, z): the -y wall whole; the +y wall in the band under the lead window; each end, kept off the pilots' walls"""
    out = [('y', -1, u, z) for u, z in lattice(A_ / 2 - V_EDGE, V_LO, V_HI)]
    out += [('y', 1, u, z) for u, z in lattice(A_ / 2 - V_EDGE, V_LO, WIN_Z0 - V_EDGE)]
    for s in (-1, 1):
        for u, z in lattice(B_ / 2 - V_EDGE, V_LO, V_HI):
            if z + VD / 2 > PILOT_Z0 - 0.5 and abs(u) + VD / 2 > PY - PILOT_KEEP:
                continue
            out.append(('x', s, u, z))
    return out


def vents(F):
    for normal, s, u, z in vent_sites():
        if normal == 'y':
            F = F.cut(diamond('y', u, z, *sorted((s * (B_ / 2 - 0.5), s * (OY + 1.0)))))
        else:
            F = F.cut(diamond('x', u, z, *sorted((s * (A_ / 2 - 0.5), s * (END_X + 1.0)))))
    return F


def box(skin=False, vent=True):
    z0, z1 = FLOOR, FLOOR + RIM
    F = BX.outer(OX, OY, z0, z1).union(end_blocks(z0, z1))
    F = F.cut(rect(-A_ / 2, A_ / 2, -B_ / 2, B_ / 2, z0 + BOT, z1 + 1))
    F = F.cut(cq.Workplane('XY').workplane(offset=z1 - BX.LEAD).rect(A_, B_).workplane(offset=BX.LEAD + 0.01)
              .rect(A_ + 2 * BX.LEAD + 0.02, B_ + 2 * BX.LEAD + 0.02).loft())
    F = F.cut(rect(WIN[0], WIN[1], B_ / 2 - 0.5, OY + 1, WIN_Z0, z1 + 1))
    top = ESC_Z0 + ESC[2]
    for normal, s, c, w in (('y', -1, -12.0, 14.0), ('y', -1, 12.0, 14.0), ('y', 1, -20.25, 4.0), ('y', 1, 20.25, 4.0)):
        F = F.union(BX.ridge(normal, s, B_ / 2, c, w, top + 0.15))
    for x, y in corners():
        F = F.cut(cyl(PC.PILOT, z1 - PC.PILOT_DEEP, z1 + 1.0, x, y))
    for x, y in PEGS:
        F = F.union(SS.peg(SS.LOC, x, y, z0))
    seat = z0 + LIP
    for x, y in SCREWS:
        F = F.cut(cyl(CB_D, seat, z0 + BOT + 1.0, x, y))
        F = F.cut(cyl(T.CLEAR, z0 - 1.0, seat + 0.5, x, y))
    return vents(F) if vent else F


def top():
    Tp = BX.top_piece(A_, B_, RIM, BX.ESC_PEGS, pads=())
    z0, z1 = TOP_Z0, TOP_Z0 + BX.LID_T
    Tp = Tp.union(end_blocks(z0, z1))
    for x, y in corners():
        Tp = Tp.cut(cyl(T.CLEAR, z0 - 1.0, z1 + 1.0, x, y)).cut(cyl(CB_D, z1 - TOP_CB, z1 + 1.0, x, y))
    return Tp


def esc_solid():
    return rect(-ESC[0] / 2, ESC[0] / 2, -ESC[1] / 2, ESC[1] / 2, ESC_Z0, ESC_Z0 + ESC[2])


def clip_drawn():
    """the spring stack's clip, hung from the top's two middle holes, blades down"""
    return SS.clip().rotate((0, 0, 0), (0, 1, 0), 180).translate((0, 0, TOP_Z0))


def clip_today():
    """today's clips as he calipered them: solid part 2.1, blades to 3.0"""
    body = rect(-SS.CLIP_D / 2, SS.CLIP_D / 2, -SS.CLIP_L / 2, SS.CLIP_L / 2, TOP_Z0 - CLIP_BODY, TOP_Z0)
    tips = rect(-SS.CLIP_D / 2, SS.CLIP_D / 2, -3.0, 3.0, TOP_Z0 - CLIP_FREE, TOP_Z0 - CLIP_BODY)
    return body, tips


def strip():
    """a piece of the real floor under one box: 2.6, 5.1 holes on the grid, nothing else (K52)"""
    hx, hy = END_X + 6.0, OY + 8.0
    F = rect(-hx, hx, -hy, hy, 0.0, FLOOR).edges('|Z').fillet(3.0)
    ox, oy = MF.lattice()
    for i in range(-4, 5):
        for j in range(-3, 3):
            x, y = ox + i * PITCH, oy + j * PITCH
            if abs(x) + BX.HOLE / 2 + 1.5 < hx and abs(y) + BX.HOLE / 2 + 1.5 < hy:
                F = BX.through(F, x, y, 0.0, FLOOR)
    return F


def build():
    return dict(strip=strip(), box=box(), fscrews=PC.union(PC.screw(x, y, FLOOR + LIP, FLOOR_L) for x, y in SCREWS),
                nuts=PC.union(PC.nut(x, y) for x, y in SCREWS), esc=esc_solid(), clip=clip_drawn(), top=top(),
                tscrews=PC.union(PC.screw(x, y, TOP_Z0 + BX.LID_T - TOP_CB, TOP_SCREW) for x, y in corners()))


def check(A):
    ok = True

    def line(what, good, got=''):
        nonlocal ok
        ok &= bool(good)
        print('  %-80s %s %s' % (what, got, 'ok' if good else 'FAIL'))
    E = A['esc']
    print('--- seated')
    for a, b in (('strip', 'box'), ('box', 'esc'), ('box', 'top'), ('top', 'esc'), ('clip', 'box'), ('tscrews', 'esc'), ('tscrews', 'top'),
                 ('fscrews', 'box'), ('fscrews', 'strip'), ('fscrews', 'esc'), ('nuts', 'strip')):
        v = vol(A[a], A[b]); line('the %s clears the %s' % (a, b), v < 1e-3, '%.3f mm3' % v)
    v = vol(A['box'], rect(-ESC[0] / 2 - 0.3, ESC[0] / 2 + 0.3, -ESC[1] / 2 - 0.3, ESC[1] / 2 + 0.3, ESC_Z0 + 1, ESC_Z0 + 10))
    line('control: an ESC 0.3 bigger each side meets the box', v > 1, '%.1f mm3' % v)
    v = vol(E, PC.union(PC.screw(x, y, FLOOR + LIP + 0.5, FLOOR_L) for x, y in SCREWS)); line('control: heads 0.5 proud of their seats meet the ESC', v > 1, '%.1f mm3' % v)
    v = vol(A['box'], PC.screw(0.0, 7.5, FLOOR + LIP, FLOOR_L)); line('control: a screw at a peg that stayed meets that peg', v > 1, '%.1f mm3' % v)
    print('--- the hold-down: the clip over the ESC (%.1f of room, as the spring stack)' % ROOM)
    body, tips = clip_today()
    line('today\'s clip: its 2.1 solid part clears the ESC', vol(body, E) < 1e-6, 'by %.1f' % (ROOM - CLIP_BODY))
    print('  today\'s clip, blades %.1f free: press the ESC %.2f (the drawn 3.75: %.2f). The 11-11 stack held with these clips in this room' %
          (CLIP_FREE, CLIP_FREE - ROOM, SS.CLIP_BODY + SS.CLIP_RISE - ROOM))
    line('the drawn clip, squeezed flat (2.25), clears the ESC', ROOM - SS.CLIP_BODY > 0, 'by %.2f' % (ROOM - SS.CLIP_BODY))
    line('the top\'s ring (1.5 deep) clears the ESC', vol(A['top'], E) < 1e-6, 'by %.1f' % (ROOM - BX.PLUG_DEEP))
    ridge_top = ESC_Z0 + ESC[2] + 0.15 + 2 * BX.RIDGE + 0.3
    line('the snap ridges stay under the top\'s ring', ridge_top < TOP_Z0 - BX.PLUG_DEEP, '%.2f under it' % (TOP_Z0 - BX.PLUG_DEEP - ridge_top))
    print('--- the screws')
    tail = FLOOR_L - LIP - FLOOR - PC.NUT_H
    line('M3 x %.0f through the %.1f under the head and the %.1f floor, the nut full, %.1f past it' % (FLOOR_L, LIP, FLOOR, tail), tail >= 0.5)
    line('head %.2f under the box floor\'s top' % (BOT - LIP - PC.HEAD_H), BOT - LIP - PC.HEAD_H >= 0.2)
    thread = TOP_SCREW - (BX.LID_T - TOP_CB)
    line('top screws: M3 x %.0f sunk %.1f, %.1f of thread in the %.1f pilot (the pack top\'s 9.0)' % (TOP_SCREW, TOP_CB, thread, PC.PILOT_DEEP), 8.0 <= thread <= PC.PILOT_DEEP - 0.5)
    line('top screw heads %.2f under the top\'s face; %.1f of top under each' % (TOP_CB - PC.HEAD_H, BX.LID_T - TOP_CB), TOP_CB - PC.HEAD_H >= 0.2)
    line('two locating pegs left, %.0f apart, on the box\'s middle' % abs(PEGS[1][1] - PEGS[0][1]), len(PEGS) == 2)
    print('  a hex key reaches each floor screw straight down the open box (%.1f wide inside, %.1f deep)' % (B_, RIM - BOT))
    print('--- hole walls (K49)')
    z1 = FLOOR + RIM
    ok &= not HW.walls(A['box'], [(x, y, PC.PILOT, z1 - PC.PILOT_DEEP, z1) for x, y in corners()], 'box: the end blocks\' 3.1 pilots (1.4 of their 1.55)', wall=1.4, mouth=0.0)
    ok &= not HW.walls(A['box'], [(x, y, CB_D, FLOOR + LIP, FLOOR + BOT) for x, y in SCREWS], 'box: the head pockets', mouth=0.0)
    ok &= not HW.walls(A['box'], [(x, y, T.CLEAR, FLOOR, FLOOR + LIP) for x, y in SCREWS], 'box: the 3.5 holes under the pockets', mouth=0.0)
    ok &= not HW.walls(A['top'], [(x, y, T.CLEAR, TOP_Z0, TOP_Z0 + BX.LID_T - TOP_CB) for x, y in corners()], 'top: the corner screw holes', mouth=0.0)
    ok &= not HW.walls(A['top'], [(x, y, CB_D, TOP_Z0 + BX.LID_T - TOP_CB, TOP_Z0 + BX.LID_T) for x, y in corners()], 'top: the head pockets', mouth=0.0)
    old_y = OY - PC.POST / 2
    T2 = A['top'].cut(cyl(CB_D, TOP_Z0 + BX.LID_T - TOP_CB, TOP_Z0 + BX.LID_T + 1, PX, old_y))
    line('control: a head pocket at the old plain hole (y %.2f) breaks out of the top' % old_y,
         bool(HW.walls(T2, [(PX, old_y, CB_D, TOP_Z0 + BX.LID_T - TOP_CB, TOP_Z0 + BX.LID_T)], 'control: a pocket at the old screw spot', mouth=0.0)))
    ok &= not HW.walls(A['top'], [(x, y, BX.HOLE, TOP_Z0, TOP_Z0 + BX.LID_T) for x, y in BX.ESC_PEGS], 'top: the floor\'s 5.1 holes (clip, stacking)')
    ok &= not HW.walls(A['strip'], [(x, y, BX.HOLE, 0.0, FLOOR) for x, y in SITES], 'strip: the 5.1 holes under the box')
    bad = HW.walls(A['box'].cut(rect(PX + 2.4, PX + 6, -OY - 1, OY + 1, 0, 100)), [(PX, PY, PC.PILOT, z1 - PC.PILOT_DEEP, z1)], 'control: the +x+y end cut back to 0.85 past its pilot', wall=1.4, mouth=0.0)
    line('control: a corner cut into the pilot\'s wall reads broken', bool(bad))
    print('--- the leads leave by the window in the finned face')
    L = rect(WIN[0] + 0.5, WIN[1] - 0.5, B_ / 2 - 0.2, OY + 30.0, WIN_Z0 + 0.5, ESC_Z0 + ESC[2])
    v = vol(A['box'].union(A['top']).union(A['tscrews']), L); line('open: the window, straight out of the finned face, from 12 up to the ESC\'s top', v < 1e-3, '%.3f mm3' % v)
    v = vol(BX.outer(OX, OY, FLOOR, FLOOR + RIM), L); line('control: a box with no window closes it', v > 1, '%.0f mm3' % v)
    print('--- heat vents (the vented pack box diamonds, 10 pitch, 7 across)')
    S = vent_sites()
    n = {k: sum(1 for v in S if (v[0], v[1]) == k) for k in (('y', -1), ('y', 1), ('x', -1), ('x', 1))}
    print('  windows: %d on the back wall, %d under the lead window, %d and %d on the ends' % (n[('y', -1)], n[('y', 1)], n[('x', -1)], n[('x', 1)]))
    solid = box(vent=False)
    gone = solid.val().Volume() - A['box'].val().Volume()
    line('the windows take %.1f cm3 out of the walls (%.0f %% of the box)' % (gone / 1000, 100 * gone / solid.val().Volume()), gone > 500)
    line('struts between windows: %.1f wide (the pack sim 2.1)' % ((VP - VD) / 2 ** 0.5), (VP - VD) / 2 ** 0.5 >= 2.0)
    sq = solid.cut(rect(-3.5, 3.5, -OY - 1, -B_ / 2 + 0.5, 20.0, 27.0)).rotate((0, 0, 0), (1, 0, 0), 180)   # control: one square window, printed mouth down
    tmp = os.path.join(config.TWIN_OUT, 'esc_through_square_ctl.stl'); write_stl(sq.translate((0, 0, -sq.val().BoundingBox().zmin)).val().wrapped, tmp)
    wall = lambda path: [o for o in OH.patches(path) if abs(o['xy'][1]) > B_ / 2 - 1 or abs(o['xy'][0]) > A_ / 2 - 1]   # anything flat-faced down in a wall
    hang = wall(tmp)
    sp = os.path.join(config.TWIN_OUT, 'esc_through_box_ctl.stl'); fb = A['box'].rotate((0, 0, 0), (1, 0, 0), 180)
    write_stl(fb.translate((0, 0, -fb.val().BoundingBox().zmin)).val().wrapped, sp)
    bp = os.path.join(config.TWIN_OUT, 'esc_through_solid_ctl.stl'); fs = solid.rotate((0, 0, 0), (1, 0, 0), 180)
    write_stl(fs.translate((0, 0, -fs.val().BoundingBox().zmin)).val().wrapped, bp)
    base = len(wall(bp))                              # the unvented box's own: the pilots' ends and the lead window's edge, both bridged
    line('the diamonds add nothing flat facing down to the walls (square control: %d more)' % (len(hang) - base), len(wall(sp)) == base and len(hang) > base,
         '%d, as the unvented box' % len(wall(sp)))
    v = vol(A['box'], rect(-A_ / 2, A_ / 2, -B_ / 2, B_ / 2, FLOOR, FLOOR + BOT)) - vol(solid, rect(-A_ / 2, A_ / 2, -B_ / 2, B_ / 2, FLOOR, FLOOR + BOT))
    line('the box floor is untouched by the windows', abs(v) < 1e-3, '%.3f mm3' % v)
    print('--- the modular floor (K52)')
    good, _ = MF.read(A['strip'], dict(box=A['box'], esc=A['esc'], top=A['top'], floor_screws=A['fscrews'], nuts=A['nuts']), 'esc through',
                      allow_under=('floor_screws', 'nuts'))
    line('drops onto the real floor; only the nuts and screw tails under it (his call)', good)
    print('  the box is %.1f x %.1f, %.1f tall with its top (the 11-10 box: 49.0 x 28.5 x 42.0)' % (2 * END_X, 2 * OY, RIM + BX.LID_T))
    return ok


def printed(A):
    flip = lambda w: w.rotate((0, 0, 0), (1, 0, 0), 180)
    return dict(esc_box_through=flip(A['box']), esc_top_through=flip(A['top']), esc_floor_strip=A['strip'])   # box mouth down, top plate down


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
        print('  %-18s %6.1f x %5.1f x %5.1f  %s %s' % (k, b.xlen, b.ylen, b.zlen, 'ok ' if h_ok else 'BAD', msg))
        print('    overhangs: %s' % ('none' if not bad else '; '.join('z %.1f at (%.0f, %.0f) %.1f mm2' % (o['z'], o['xy'][0], o['xy'][1], o['hang']) for o in bad)))
        paths[k] = p
    return good, paths


def slice_plate(paths):
    """two boxes and two tops on one plate, the pockets and the floor bridge on supports from the plate only"""
    r = subprocess.run([sys.executable, os.path.join(config.REPO, 'tools', 'orca.py'), paths['esc_box_through'], paths['esc_box_through'],
                        paths['esc_top_through'], paths['esc_top_through'], '--draft',
                        '--set', 'enable_support=1', '--set', 'support_on_build_plate_only=1',
                        '--set', 'brim_type=outer_only', *PS.GRIP, '--name', 'esc_through_x2'],
                       capture_output=True, text=True)
    print(r.stdout.strip()[-700:] or r.stderr[-800:])
    m = re.search(r'^\s+(.+?), ([\d.]+) g,', r.stdout, re.M)
    return dict(time=m.group(1).strip(), g=float(m.group(2))) if m else {}


def page(A, info):
    half = rect(-200, 200, -200, 0, -50, 200)          # cut away the -y half of the box and top, so the ESC, clip and pockets show
    old = SS.esc_box().translate((0, 75.0, 0))
    COL = dict(strip=0x8fa3b8, box=0xe0b35c, fscrews=0x55585e, nuts=0x8a8d93, esc=0x3d6fb0, clip=0xd9604a, top=0x5fb3a1, tscrews=0x55585e, old=0x9aa0a8)
    NAME = dict(strip='Floor (a piece of the real one)', box='ESC box (cut)', fscrews='4 floor screws, M3 x 8', nuts='4 nuts under the floor', esc='Your ESC, 45 x 24 x 34',
                clip='TPU clip', top='Top (cut)', tscrews='4 top screws, M3 x 10, heads sunk', old='The 11-10 box, for comparing')
    items = []
    for k in ('strip', 'box', 'fscrews', 'nuts', 'esc', 'clip', 'top', 'tscrews', 'old'):
        # the box and top go in twice, cut and whole; the page's "Cut in half" button picks which shows (Zach 2026-11-22: "we lost the option to turn off the cut")
        for cut, w in (((True, A[k].cut(half)), (False, A[k])) if k in ('box', 'top') else ((None, old if k == 'old' else A[k]),)):
            V, F = mesh_of(w, 0.04)
            items.append(dict(k=k, name=NAME[k].replace(' (cut)', ''), color=COL[k], cut=cut, v=base64.b64encode(V.tobytes()).decode(), f=base64.b64encode(F.tobytes()).decode()))
    meta = dict(info=info, long=2 * END_X, wide=2 * OY, tall=RIM + BX.LID_T)
    html = open(os.path.join(HERE, 'esc_through_view_template.html'), encoding='utf-8').read().replace('/*DATA*/', 'window.PARTS=' + json.dumps(items) + ';window.META=' + json.dumps(meta) + ';')
    p = os.path.join(config.TWIN_OUT, 'esc_through_view.html')
    open(p, 'w', encoding='utf-8').write(html)
    print('wrote %s (%.1f MB)' % (p, len(html) / 1e6))


if __name__ == '__main__':
    A = build()
    good = check(A)
    g2, paths = export(A); good &= g2
    ip = os.path.join(config.TWIN_OUT, 'esc_through_info.json')
    info = slice_plate(paths) if 'slice' in sys.argv[1:] else (json.load(open(ip)) if os.path.exists(ip) else {})
    json.dump(info, open(ip, 'w'))
    if os.path.exists(os.path.join(HERE, 'esc_through_view_template.html')):
        page(A, info)
    print('checks:', 'all pass' if good else 'SOMETHING FAILED')
    sys.exit(0 if good else 1)
