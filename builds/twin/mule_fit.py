"""The mule's fit, motors inside or outside (2026-11-27). Zach picked the mule's floor as the next piece, the plain box, floor first.
Where the four JGB37-520s go: B on the floor inside the box, on their L brackets; C in printed pods outside the side walls, the way
every sim body carried its motors (chassis-v2 wheels.py, sim/gauges/body.py). His call: "Lets make a sim for fitting whichever
decision im leaning b or c", then "Fit, then drive": pack every box into each, then read each as a sim robot on the gauges.

    python builds/twin/mule_fit.py          # pack the boxes into B and C, check, write out/mule_fit_view.html and out/mule_specs.pkl
    python builds/twin/mule_fit.py check    # the checks and their controls only

Frame: the brain box planner's (x 0..250 along the floor, y across, z up from the floor's underside, the floor 0..2.6). The sim's
frame (robots.spec) has the ground at z 0 and x centred on the floor: x - 125, z + belly.

Nothing here is a design. The motor, bracket and wheel are the listing's numbers (sim/gauges/SHOPPING.md, 2026-11-11) and guesses,
marked *, until the 330s, brackets and wheels arrive and get measured. The boxes are each generator's as drawn today, at the slicer's
grams and the parts' guessed grams (brain_planner.units).
"""
import copy, json, os, pickle, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import numpy as np
import cadquery as cq
import config
import brain_planner as BP
from peg_test import FLOOR, PITCH

CAP = BP.CAP                                   # 250 x 139.5: the floor the boxes go on (the planner's cap)
HW = CAP[1] / 2                                # 69.75
# the drive. 2026-11-29: his caliper on the 330 motor and wheel kit (process/checks/measures/mule_floor.csv) and the listing's
# drawings (aliexpress.us/item/3256807403055518) replace the 11-27 listing numbers. Marked * where it is still a guess
R_W, TW_W = 33.75, 27.0                        # wheel 67-68 across, 27 wide (his caliper; the listing's 65 superseded)
GB_D, GB_L = 37.0, 22.0                        # gearbox: 37 face (his caliper), 22 long for the ~320 rpm ratio (drawing; his 176's is 24)
ENC_D, ENC_L = 32.0, 1.6                       # * the encoder board's thickness (inside his A either way)
CAN_D, CAN_L = 33.0, 46.0 - GB_L - ENC_L       # can 33 (his); his A: 46 from the gearbox face to the board's back
PLUG_D, PLUG_L = 14.0, 10.5                    # the plug stands 10.5 past the board (his B); its width and place on the board *
SHAFT_D, SHAFT_L, SHAFT_OFF = 6.0, 20.0, 7.0   # shaft 6 (his), 20 face to tip (his D), 7 off the centre (drawing; his E agrees, read to the boss)
CENTRE_UP = 27.0                               # bracket: the gearbox centre over the base (its shaft holes at 20 and 34: the shaft 7 off)
BR_T, BR_W = 1.5, 40.0                         # bracket plate (his "~1.5", an estimate) and width (his 40); the drawing's 3.2, 40.2 superseded
BR_D, BR_H = 40.0, 47.0                        # base depth (his 40; the drawing's 43) and face height to the round end's top (his 47)
WHEEL_E = 14.0                                 # * gearbox face to the wheel's inner face: his "~14", an estimate (was 3 from the bracket)
POD_R, POD_LIP, POD_GAP = 22.0, 2.5, 3.0       # C: the Trainer's pod tube (OD 44), its lip, the floor's edge to the encoder end*
AX = (BR_W / 2, CAP[0] - BR_W / 2)             # * axles 20.1 and 229.9: the brackets flush with the floor's ends; C on the same axles
# superseded 12-10: M_MOTOR, M_BRACKET, M_POD, M_FLOOR = 140.0, 85.0, 20.0, 70.0 (the motor's table; the steel L from the drawing's volume; a pod; the thin plate)
M_MOTOR, M_BRACKET, M_POD, M_FLOOR = 162.0, 31.0, 20.0, 122.0  # g: his scale 12-10 (motor with head on; the steel L, 31 and 33); the pod a guess; the thick floor (Orca, 12-06)
M_WHEEL = 34.0                                 # g: his scale 12-10, the kit wheel (the sim's scaled Trainer wheel, 76.5, superseded)
SHELF_T, M_SHELF = 2.6, 30.0                   # * a shelf for a box with no place (B's Pi box): drive sim only, not drawn
V_2S = 7.4 / 12.0                              # * 2S on 12 V motors: stall torque and no-load speed both scale with the voltage
MOTOR_L = GB_L + CAN_L + ENC_L + PLUG_L        # 56.5, the gearbox face to the plug's end (his A + B)
LEAD_TURN = 6.0                                # * room a six-wire lead needs to turn behind a plug that points straight back
OPTS = {
    'B': dict(name='B: motors on the floor, inside', belly=R_W - (CENTRE_UP - SHAFT_OFF) - FLOOR, axle=FLOOR + CENTRE_UP - SHAFT_OFF,
              centre=FLOOR + CENTRE_UP, inside=True),
    'C': dict(name='C: motors in pods outside', belly=21.0, axle=R_W - 21.0, centre=R_W - 21.0 + SHAFT_OFF, inside=False),
}
# C's floor sits level with the gearboxes' bottoms (nothing forces it lower). 'C low' (drive only) puts it at B's height, so B against
# C low reads the width alone and C against C low the belly alone.
DRIVE_ONLY = {'C low': dict(OPTS['C'], name='C low: pods outside, the floor at B\'s height', belly=OPTS['B']['belly'],
                            axle=R_W - OPTS['B']['belly'], centre=R_W - OPTS['B']['belly'] + SHAFT_OFF)}
OUT = config.TWIN_OUT
UNITS_PKL = os.path.join(OUT, 'mule_units.pkl')
# 2026-11-29: the mule floor's holes start 7.5 from its front edge (they were at 0, 15, ...). On the old rows a pack box could
# end no nearer the front than 191; on these it reaches 1.3 off the front brackets and ends at 183.5, which leaves the Pi shelf's
# leg box its strip in front of the rear brackets (pi_shelf.py). The mule floor is a new part, so where its rows start is its own pick.
LAT_X = 7.5                                    # *
BP.lattice = lambda: (LAT_X, 7.5)
SHELVED = {'B': ['pi']}                        # boxes that ride on a drawn shelf, not on the floor (pi_shelf.py)
# 2026-11-29: the packer stacked both pack boxes (313 g each) on one side, 8.7 mm off the middle across; Zach: "theres no fucking way
# that balance is right". A pack box stays on the floor: a box on top of it keeps its lid shut (a pack swaps by hand, 11-08), and two
# packs on one side tip the robot. Boxes may still ride on a pack's top
FLOOR_ONLY = ('pack',)
BALLAST = ()                                   # **superseded 2026-12-06**: the scale read 54.5 % on the Pi end (9 mm that way), so no
                                               # ballast; Zach: "Yes, drop it". Was ('B',), 2026-11-29 "Yes, add ballast" for B's tail-heaviness


def PS_top(o):
    """the top of a box on o's drawn shelf, so the ballast doesn't make the robot taller"""
    if not SHELVED.get(o):
        return 0.0
    import pi_shelf as PS
    return PS.PI_BOX[5]


def ycyl(x, z, r, y0, y1):
    y0, y1 = sorted((y0, y1))
    return cq.Solid.makeCylinder(r, y1 - y0, cq.Vector(x, y0, z), cq.Vector(0, 1, 0))


def box3(x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def wp(*solids):
    w = cq.Workplane('XY')
    s = solids[0]
    for o in solids[1:]:
        s = s.fuse(o)
    return w.add(s)


def drive(o):
    """one option's drive, per corner: the solids (planner frame) and the numbers the fit and the sim need"""
    o = OPTS.get(o, DRIVE_ONLY.get(o)) if isinstance(o, str) else o
    corners = []
    for ax in AX:
        for s in (1, -1):
            c = dict(x=ax, s=s)
            if o['inside']:
                face = HW                                             # the bracket's face, outer side, flush with the floor's edge
                y_gb = face - BR_T                                    # the gearbox face against the bracket
                c['bracket'] = [box3(ax - BR_W / 2, ax + BR_W / 2, s * (face - BR_D), s * face, FLOOR, FLOOR + BR_T),
                                box3(ax - BR_W / 2, ax + BR_W / 2, s * (face - BR_T), s * face, FLOOR, FLOOR + BR_H)]
                inward = -1
            else:
                y_enc = HW + POD_GAP                                  # the plug's end, just outside the floor's edge
                y_gb = y_enc + MOTOR_L
                inward = -1
                c['pod'] = [ycyl(ax, o['centre'], POD_R, s * HW, s * (y_gb + POD_LIP))]
            y_wheel0 = y_gb + WHEEL_E                                 # his E: the coupling sets it, the same in B and C
            segs, y = [], y_gb
            for d, L in ((GB_D, GB_L), (CAN_D, CAN_L), (ENC_D, ENC_L), (PLUG_D, PLUG_L)):
                segs.append(ycyl(ax, o['centre'], d / 2, s * y, s * (y + inward * L))); y += inward * L
            c['motor'] = segs
            c['y_gb'], c['y_end'] = y_gb, y                           # the gearbox face and the encoder end (unsigned)
            c['shaft'] = ycyl(ax, o['axle'], SHAFT_D / 2, s * y_gb, s * (y_gb + SHAFT_L))
            c['wheel'] = ycyl(ax, o['axle'], R_W, s * y_wheel0, s * (y_wheel0 + TW_W))
            c['y_wheel'] = y_wheel0 + TW_W / 2
            corners.append(c)
    return o, corners


def keep_outs(o, shelf=True):
    """B's motors and brackets inside the floor, and the Pi shelf (shelf=False leaves it off): (2D on the floor, 3D boxes). C has none"""
    o, corners = drive(o)
    k2, k3 = [], []
    if not o['inside']:
        return k2, k3
    for c in corners:
        s, ax = c['s'], c['x']
        y0, y1 = sorted((s * c['y_end'], s * HW))
        k2.append((ax - BR_W / 2, ax + BR_W / 2, y0, y1))
        k3.append((ax - BR_W / 2, ax + BR_W / 2, y0, y1, FLOOR, max(FLOOR + BR_H, o['centre'] + GB_D / 2)))
    if shelf:                                         # B only (C has nothing inside): the Pi shelf, its deck and the Pi box on it
        import pi_shelf as PS
        s2, s3 = PS.keep_outs(); k2 += s2; k3 += s3
    return k2, k3


def units():
    if os.path.isfile(UNITS_PKL) and all(os.path.getmtime(UNITS_PKL) > os.path.getmtime(os.path.join(HERE, f))
                                         for f in os.listdir(HERE) if f.endswith('.py') and f not in ('mule_fit.py', 'pi_shelf.py')):
        return pickle.load(open(UNITS_PKL, 'rb'))
    U = BP.units(); pickle.dump(U, open(UNITS_PKL, 'wb')); return U


def hits(ext, k3):
    return any(ext[0] < k[1] - 0.01 and k[0] < ext[1] - 0.01 and ext[2] < k[3] - 0.01 and k[2] < ext[3] - 0.01
               and ext[4] < k[5] - 0.01 and k[4] < ext[5] - 0.01 for k in k3)


def fits(ents, by, k3):
    """the planner's layout check (in the cap, no overlaps, stacked spots on free holes) and nothing inside a keep-out"""
    ext = BP.layout_ok(ents, by)
    if ext is None:
        return None
    return None if any(hits(e, k3) for e in ext.values()) else ext


def pack(U, k2, k3):
    """the planner's auto-pack (biggest first, bottom-left, stacked when the floor is full) with the keep-outs taken"""
    place0, stack0 = BP.place_ok, BP.stack_on
    BP.place_ok = lambda fp, x, y, r, placed, cap=CAP, gap=1.0: place0(fp, x, y, r, list(placed) + [list(k) for k in k2], cap, gap)
    BP.stack_on = lambda u, sup, used, placed3d: stack0(u, sup, used, list(placed3d) + list(k3))
    try:
        return BP.auto_pack(U)
    finally:
        BP.place_ok, BP.stack_on = place0, stack0


def balance(U, start, k3, hmax=1e9, iters=4000, seed=1, fixed=()):
    """hill-climb the boxes' balance toward the middle between the axles, keeping a move only if everything still fits (the
    planner's balance_search, without the quarter box). fixed: (g, x, y) that don't move (a box on a shelf), counted in the balance"""
    rng = random.Random(seed); by = {u['key']: u for u in U}; target = (sum(AX) / 2, 0.0)
    cur = [dict(key=e['key'], i=e['i'], x=e['x'], y=e['y'], r=e['r'], on=e.get('on'), coins=e.get('coins', 0)) for e in start if e.get('x') is not None]
    assert fits(cur, by, k3) is not None, 'the start layout does not fit'
    def com(ents):
        c = np.asarray(BP.com(ents, U)[:2], float); m = sum(BP.mass_of(by[e['key']], e.get('coins', 0)) for e in ents)
        g = sum(f[0] for f in fixed)
        return (c * m + sum(f[0] * np.array(f[1:3]) for f in fixed)) / (m + g) if fixed else c
    dist = lambda ents: (lambda c: np.hypot(c[0] - target[0], c[1] - target[1]))(com(ents))
    best = dist(cur); nx, ny = int(CAP[0] / PITCH) + 2, int(CAP[1] / PITCH) + 2
    for _ in range(iters):
        new = copy.deepcopy(cur); e = rng.choice(new); eid = '%s-%d' % (e['key'], e['i'])
        riders = [q for q in new if q.get('on') == eid]; mv = rng.random()
        if e['key'] == 'coins' and rng.random() < 0.4:                 # the quarter box: a few quarters more or fewer
            e['coins'] = max(0, min(by['coins']['coin_max'], e.get('coins', 0) + rng.choice((-3, -2, -1, 1, 2, 3))))
        elif mv < 0.55:
            r = e['r'] if riders else rng.choice((0, 1, 2, 3)); dx, dy = BP.snap_offset(by[e['key']]['sites'][0], r)
            x, y = rng.randrange(0, nx) * PITCH + dx, rng.randrange(-ny, ny) * PITCH + dy; ox, oy = x - e['x'], y - e['y']
            e.update(x=x, y=y, r=r, on=None)
            for q in riders:
                q['x'] += ox; q['y'] += oy
        elif mv < 0.85 and not riders:
            sups = [q for q in new if by[q['key']]['holes'] and q is not e and q.get('on') != eid]
            if not sups:
                continue
            s_ = rng.choice(sups); holes = [(s_['x'] + a, s_['y'] + b) for a, b in (BP.rot_pt(h, s_['r']) for h in by[s_['key']]['holes'])]
            r = rng.choice((0, 1, 2, 3)); site = BP.rot_pt(by[e['key']]['sites'][0], r); h = rng.choice(holes)
            e.update(x=h[0] - site[0], y=h[1] - site[1], r=r, on='%s-%d' % (s_['key'], s_['i']))
        else:
            o_ = rng.choice([q for q in new if q is not e])
            e['x'], o_['x'], e['y'], o_['y'], e['r'], o_['r'], e['on'], o_['on'] = o_['x'], e['x'], o_['y'], e['y'], o_['r'], e['r'], o_['on'], e['on']
        if any(q['key'] in FLOOR_ONLY and q.get('on') for q in new):
            continue
        ext = fits(new, by, k3)
        if ext is None or tallest(ext) > hmax + 0.01 or any(e['key'] in FLOOR_ONLY and ext[id(e)][2] < 0 < ext[id(e)][3] for e in new):
            continue
        d = dist(new)
        if d < best - 1e-6:
            cur, best = new, d
    return cur, best


def tallest(ext):
    return max(a[5] for a in ext.values())


def pack_order(U, order, k2, k3, corner):
    """the planner's auto-pack on a given order of boxes, the floor's keep-outs taken; each box goes to the free spot nearest the corner
    (sx, sy) (bottom-left is (1, 1)); what won't fit on the floor goes onto a floor box's top"""
    placed, out = [], []
    sx, sy = corner
    for u, i in order:
        best = None
        for r in (0, 1):
            dx, dy = BP.snap_offset(u['sites'][0], r)
            for xi in range(0, int(CAP[0] / PITCH) + 2):
                for yj in range(-int(CAP[1] / PITCH) - 2, int(CAP[1] / PITCH) + 2):
                    x, y = xi * PITCH + dx, yj * PITCH + dy
                    a = BP.place_ok(u['foot'], x, y, r, placed + [list(k) for k in k2])
                    if a and not (u['key'] in FLOOR_ONLY and a[2] < 0 < a[3]):     # a pack keeps to one side (2026-11-29)
                        key = (sx * (a[0] if sx > 0 else a[1]), sy * (a[2] if sy > 0 else a[3]))
                        if best is None or key < best[0]:
                            best = (key, a, x, y, r)
        if best is None:
            out.append(dict(key=u['key'], i=i, x=None, y=None, r=0, u=u)); continue
        placed.append(best[1]); out.append(dict(key=u['key'], i=i, x=best[2], y=best[3], r=best[4], u=u, floor=best[1]))
    placed3d = [(o['floor'][0], o['floor'][1], o['floor'][2], o['floor'][3], FLOOR, o['u']['h']) for o in out if o['x'] is not None] + list(k3)
    used = []
    for o in out:
        if o['x'] is not None or o['key'] in FLOOR_ONLY:
            continue
        for sup in sorted([q for q in out if q.get('floor') and q['u']['holes']], key=lambda q: -len(q['u']['holes'])):
            got = BP.stack_on(o['u'], dict(x=sup['x'], y=sup['y'], r=sup['r'], top_z=sup['u']['top_z'], holes=sup['u']['holes']), used, placed3d)
            if got:
                o.update(x=got[0], y=got[1], r=got[2], on='%s-%d' % (sup['key'], sup['i'])); placed3d.append(got[3]); used += got[4]
                break
    return [{k: v for k, v in o.items() if k not in ('u', 'floor')} for o in out]


def pack_search(U, k2, k3, tries=600, seed=3):
    """many packing orders and corners: the layout that places the most boxes, then stands lowest, then balances best"""
    rng = random.Random(seed); by = {u['key']: u for u in U}; inst = [(u, i) for u in U for i in range(u['count'])]
    area = lambda t: (t[0]['foot'][1] - t[0]['foot'][0]) * (t[0]['foot'][3] - t[0]['foot'][2])
    target = (sum(AX) / 2, 0.0); best = None
    for t in range(tries):
        order = sorted(inst, key=lambda q: -area(q)) if t == 0 else (
            sorted(inst, key=lambda q: -area(q) * (0.3 + 1.4 * rng.random())) if t % 2 else rng.sample(inst, len(inst)))
        corner = (1, 1) if t == 0 else (rng.choice((1, -1)), rng.choice((1, -1)))
        out = pack_order(U, order, k2, k3, corner)
        ents = [e for e in out if e['x'] is not None]
        ext = fits(ents, by, k3)
        if ext is None:
            continue
        c = BP.com(ents, U)
        score = (-len(ents), tallest(ext), np.hypot(c[0] - target[0], c[1] - target[1]))
        if best is None or score < best[0]:
            best = (score, out)
    return best[1]


def shelved_masses(o, U):
    """(g, x, y) of the boxes riding on o's drawn shelf, for the balance"""
    if not SHELVED.get(o):
        return []
    import pi_shelf as PS
    by = {u['key']: u for u in U}
    return ([(BP.mass_of(by[k]), PS.PI_X, 0.0) for k in SHELVED[o] if k in by] +
            [(PS.M_SHELF, (PS.SHELF_BOX[0] + PS.SHELF_BOX[1]) / 2, 0.0)])


SMALL = ('imu', 'ina')                         # boards so small they fit almost anywhere: the quarter box picks its spot first


def spots(u, ents, by):
    """every place unit u could go: each floor spot on the lattice, each spot on a placed box's top holes, every quarter turn"""
    out = []
    for r in (0, 1, 2, 3):
        site = BP.rot_pt(u['sites'][0], r); dx, dy = BP.snap_offset(u['sites'][0], r)
        for xi in range(-1, int(CAP[0] / PITCH) + 2):
            for yj in range(-int(CAP[1] / PITCH) - 2, int(CAP[1] / PITCH) + 2):
                out.append((xi * PITCH + dx, yj * PITCH + dy, r, None))
        for s_ in ents:
            for h in by[s_['key']]['holes']:
                hx, hy = BP.rot_pt(h, s_['r'])
                out.append((s_['x'] + hx - site[0], s_['y'] + hy - site[1], r, '%s-%d' % (s_['key'], s_['i'])))
    return out


def ballast(coin, U, ents, k3, fixed=(), hmax=1e9):
    """the quarter box (coin_box.py), placed and filled to bring the balance nearest the middle between the axles: tried on every free
    floor spot and every free spot on a top, with every fill from empty to full (Zach, 2026-11-29: "Yes, add ballast", to trim the Pi
    shelf's tail-heaviness). The small boards (SMALL) are lifted off first and put back after, each where it balances best: the first
    try left the IMU and INA219 on the only front spots and the full box landed in the middle, 6.1 -> 5.8 mm. Returns (entries, offset
    before, offset after) or None"""
    UA = list(U) + [coin]; by = {u['key']: u for u in UA}; mid = sum(AX) / 2
    def off(es):
        c = np.asarray(BP.com(es, UA)[:2], float); m = sum(BP.mass_of(by[e['key']], e.get('coins', 0)) for e in es)
        g = sum(f[0] for f in fixed)
        c = (c * m + sum(f[0] * np.array(f[1:3]) for f in fixed)) / (m + g) if fixed else c
        return float(np.hypot(c[0] - mid, c[1]))
    def ok(es):
        ext = fits(es, by, k3)
        return ext is not None and tallest(ext) <= hmax + 0.01
    before = off(ents)
    small_ids = {'%s-%d' % (e['key'], e['i']) for e in ents if e['key'] in SMALL}
    base = [e for e in ents if e['key'] not in SMALL and e.get('on') not in small_ids]
    lifted = [e for e in ents if e not in base]
    best = None
    for x, y, r, on in spots(coin, base, by):
        e = dict(key='coins', i=0, x=x, y=y, r=r, on=on, coins=0)
        if not ok(base + [e]):
            continue
        for k in range(0, coin['coin_max'] + 1):
            e2 = dict(e, coins=k); d = off(base + [e2])
            if best is None or d < best[0] - 1e-9:
                best = (d, e2)
    if best is None:
        return None
    now = base + [best[1]]
    for e in sorted(lifted, key=lambda q: -BP.mass_of(by[q['key']])):       # each small board back where it balances best
        pick = None
        for x, y, r, on in spots(by[e['key']], now, by):
            e2 = dict(key=e['key'], i=e['i'], x=x, y=y, r=r, on=on)
            if ok(now + [e2]):
                d = off(now + [e2])
                if pick is None or d < pick[0] - 1e-9:
                    pick = (d, e2)
        if pick is None:
            return None
        now.append(pick[1])
    cb = next(e for e in now if e['key'] == 'coins')                     # the fill again, with every board back
    cb['coins'] = min(range(coin['coin_max'] + 1), key=lambda k: off([q if q is not cb else dict(cb, coins=k) for q in now]))
    return now, before, off(now)


def layout(U, o, seeds=12, coin=None):
    fixed = shelved_masses(o, U)
    U = [u for u in U if u['key'] not in SHELVED.get(o, [])]
    k2, k3 = keep_outs(o); by = {u['key']: u for u in U}
    packed = pack_search(U, k2, k3)
    left = [p for p in packed if p['x'] is None]
    if left:
        return dict(packed=packed, left=[p['key'] for p in left], balanced=None)
    h0 = tallest(fits(packed, by, k3))
    runs = [balance(U, packed, k3, hmax=h0, seed=s, fixed=fixed) for s in range(1, seeds + 1)]
    ents, d = min(runs, key=lambda r: r[1])
    out = dict(packed=packed, left=[], balanced=ents, off=d, tallest=h0)
    if coin is not None and o in BALLAST:                    # the quarter box, then every box re-balanced with it, no taller
        hmax = max(h0, *(PS_top(o),))
        got = ballast(coin, U, ents, k3, fixed, hmax=hmax)
        if got:
            UC = list(U) + [coin]
            runs = [balance(UC, got[0], k3, hmax=hmax, seed=s, fixed=fixed) for s in range(1, seeds + 1)]
            ents2, d2 = min(runs, key=lambda r: r[1])
            cb = next(e for e in ents2 if e['key'] == 'coins')
            out['balanced'] = ents2; out['off'] = d2; out['ballast'] = dict(coins=cb['coins'], before=got[1], after=d2)
    return out


def extents(ents, by):
    return BP.layout_ok(ents, by)


def shelf(U, ents, k3, key):
    """a box that found no place, on a shelf over one end of the floor: turned so its long side runs across, the shelf 1 over the
    tallest thing under it. The end whose shelf leaves the balance nearer the middle. Returns (x0, x1, y0, y1, z0, z1), the shelf's z"""
    by = {u['key']: u for u in U}; u = by[key]; ext = list(BP.layout_ok(ents, by).values()) + list(k3)
    L, W = sorted((u['foot'][1] - u['foot'][0], u['foot'][3] - u['foot'][2]))
    best = None
    for x0 in (0.0, CAP[0] - L):
        x1 = x0 + L; y0, y1 = -W / 2, W / 2
        under = max([a[5] for a in ext if a[0] < x1 and x0 < a[1] and a[2] < y1 and y0 < a[3]] + [FLOOR])
        z0 = under + 1.0 + SHELF_T
        b = (x0, x1, y0, y1, z0, z0 + u['h'] - FLOOR)
        c = BP.com(ents, U); m = sum(BP.mass_of(by[e['key']]) for e in ents); w = BP.mass_of(u)
        d = abs((c[0] * m + w * (x0 + x1) / 2) / (m + w) - sum(AX) / 2)
        if best is None or d < best[0]:
            best = (d, b, under + 1.0)
    return best[1], best[2]


def spec_items(U, ents, o, extra=()):
    """(items, half-sizes, hulls) in the sim's frame: ground at z 0, x centred on the floor. extra: (name, g, box) on shelves"""
    o, corners = drive(o)
    by = {u['key']: u for u in U}; ext = extents(ents, by); X0, dz = CAP[0] / 2, o['belly']
    T = lambda p: (p[0] - X0, p[1], p[2] + dz)
    items, half = [], {}
    for e in ents:
        a = ext[id(e)]; u = by[e['key']]; n = '%s-%d' % (e['key'], e['i'])
        items.append((n, BP.mass_of(u, e.get('coins', 0)), T(((a[0] + a[1]) / 2, (a[2] + a[3]) / 2, a[4] + 0.4 * (a[5] - a[4])))))
        half[n] = ((a[1] - a[0]) / 2, (a[3] - a[2]) / 2, 0.4 * (a[5] - a[4]))
    items.append(('floor', M_FLOOR, T((X0, 0.0, FLOOR / 2)))); half['floor'] = (CAP[0] / 2, HW, FLOOR / 2)
    for n, g, a in extra:
        items.append((n, g, T(((a[0] + a[1]) / 2, (a[2] + a[3]) / 2, a[4] + 0.4 * (a[5] - a[4]))))); half[n] = ((a[1] - a[0]) / 2, (a[3] - a[2]) / 2, 0.4 * (a[5] - a[4]))
    top = max([a[5] for a in ext.values()] + [a[5] for _, _, a in extra])
    for k, c in enumerate(corners):
        s = c['s']; ym = s * (c['y_gb'] + c['y_end']) / 2
        items.append((f'motor{k}', M_MOTOR, T((c['x'], ym, o['centre'])))); half[f'motor{k}'] = (GB_D / 2, MOTOR_L / 2, GB_D / 2)
        if o['inside']:
            items.append((f'bracket{k}', M_BRACKET, T((c['x'], s * (HW - BR_D / 3), FLOOR + BR_H / 3))))
        else:
            items.append((f'pod{k}', M_POD, T((c['x'], s * (HW + c['y_gb'] + POD_LIP) / 2, o['centre']))))
    body = np.array([T((x, y, z)) for x in (0.0, CAP[0]) for y in (-HW, HW) for z in (0.0, top)])
    hulls = [body]
    if not o['inside']:
        for c in corners:
            s = c['s']; a = np.linspace(0, 2 * np.pi, 12, endpoint=False)
            ring = lambda yy: np.c_[c['x'] + POD_R * np.cos(a), np.full(12, s * yy), o['centre'] + POD_R * np.sin(a)]
            hulls.append(np.array([T(p) for p in np.vstack([ring(HW), ring(c['y_gb'] + POD_LIP)])]))
    axles = [(c['x'] - X0, c['s'] * c['y_wheel']) for c in corners]
    return items, half, hulls, axles, top


def spec(U, ents, o, name, extra=()):
    """a robots.spec for the gauges: the boxes where they're packed, the floor, the motors and brackets or pods; the listing's wheels;
    the sim's 37 mm gearmotor at 2S"""
    sys.path.insert(0, config.GAUGES); import robots as RB
    o = OPTS.get(o, DRIVE_ONLY.get(o)) if isinstance(o, str) else o
    items, half, hulls, axles, top = spec_items(U, ents, o, extra)
    M, G, I = RB.inertia(items, half)
    m0, i0 = RB.wheel_mass(R_W)                    # the Trainer wheel's spread of mass, scaled to his wheel's grams
    sp = RB.spec(name, hulls, M, G, I, axles, R_W, TW=TW_W, m_w=M_WHEEL, I_w=i0 * M_WHEEL / m0, notes=[o['name'], 'listing drive, 2S', f'belly {o["belly"]:.1f}'])
    sp['motor'] = dict(sp['motor'], stall=sp['motor']['stall'] * V_2S, w0=sp['motor']['w0'] * V_2S)
    return sp


def check(U=None, L=None):
    """the fit's checks, each with its control. Returns the number failed"""
    U = U or [u for u in units() if u['key'] != 'coins']; by = {u['key']: u for u in U}; bad = 0
    def ok(what, good, got):
        nonlocal bad
        bad += not good; print(('PASS ' if good else 'FAIL ') + what + (': ' + got if got else ''))
    L = L or {k: layout(U, k) for k in OPTS}
    for k in OPTS:
        o, corners = drive(k)
        for c in corners:
            w0 = c['y_wheel'] - TW_W / 2
            stop = c['y_gb'] + (POD_LIP if not o['inside'] else BR_T * 0)
            ok(f'{k}: wheel {c["x"]:.0f},{c["s"]:+d} clear of its {"bracket" if o["inside"] else "pod"}', w0 > stop + 0.5 and w0 > HW, f'inner face {w0:.2f}, {"bracket" if o["inside"] else "lip"} {stop:.2f}')
            ok(f'{k}: shaft reaches the wheel', c['y_gb'] + SHAFT_L > w0 + 5.0, f'tip {c["y_gb"] + SHAFT_L:.1f}, wheel from {w0:.1f}')
            if o['inside']:
                ok(f'{k}: motor bottom over the floor', o['centre'] - GB_D / 2 > FLOOR + 0.5, f'{o["centre"] - GB_D / 2 - FLOOR:.1f} over the floor')
                ok(f'{k}: the two motors across clear each other', c['y_end'] > 0.5, f'plug end {c["y_end"]:.2f} off the centre line')
                # retired 2026-11-29: "a lead can turn behind a plug that points straight back". His photos: the plug's wires leave
                # sideways along the encoder board, so nothing turns between the two motors across
            else:
                ok(f'{k}: motor outside the floor', c['y_end'] > HW + 0.5, f'encoder end {c["y_end"]:.1f}')
        ok(f'{k}: the axle at the wheel radius over the ground', abs(o['belly'] + o['axle'] - R_W) < 1e-6, f'belly {o["belly"]:.1f} + axle {o["axle"]:.1f}')
        r = L[k]
        if r['left']:                                         # a finding about the option, not a broken check
            print(f'FINDING {k}: no place for ' + ', '.join(r['left']) + ' (on the floor or on a top), over every packing order tried')
        else:
            ok(f'{k}: every box placed', True, f'{sum(1 for e in r["balanced"] if e.get("on"))} stacked')
        if r['balanced']:
            k3 = keep_outs(k)[1]
            ok(f'{k}: the balanced layout fits (the planner\'s check and the keep-outs)', fits(r['balanced'], by, k3) is not None, '')
            stacked_packs = [e for e in r['balanced'] if e['key'] in FLOOR_ONLY and e.get('on')]
            ok(f'{k}: every pack box on the floor, its lid free of other packs', not stacked_packs, f'{len(stacked_packs)} stacked')
            ext = BP.layout_ok(r['balanced'], by)
            sides = [1 if ext[id(e)][2] >= 0 else -1 if ext[id(e)][3] <= 0 else 0 for e in r['balanced'] if e['key'] in FLOOR_ONLY]
            ok(f'{k}: one pack box each side', sorted(sides) == [-1, 1], f'sides {sides}')
    ok('control: a pack box set on the other pack reads as stacked', any(e['key'] in FLOOR_ONLY and e.get('on') for e in
       [dict(key='pack', i=0, x=0, y=0, r=0, on=None), dict(key='pack', i=1, x=0, y=0, r=0, on='pack-0')]), '')
    # controls: a box put on a motor reads as a clash in B, and the same spot is free in C (no motors inside)
    k3B = keep_outs('B')[1]
    u = by['esc']; ent = [dict(key='esc', i=0, x=AX[0] + 30.0, y=0.5 * (HW + drive('B')[1][0]['y_end']), r=0, on=None)]
    snapB = fits(ent, by, k3B); snapC = fits(ent, by, keep_outs('C')[1])
    ok('control: an ESC box set on B\'s front motor reads as a clash', snapB is None, '')
    ok('control: the same ESC box in C fits (no motors inside)', snapC is not None, '')
    # control: the two motors across would clash if they reached 12 further in
    ok('control: the motors 12 further in read as touching across', not (drive('B')[1][0]['y_end'] - 12.0 > 0.5), '')
    # control: the shelf is a keep-out: a block in the leg box's strip clashes with it, and not with the shelf left off
    blk = (190.0, 205.0, 30.0, 40.0, FLOOR, 20.0)           # inside the +y leg box (the middle is open by design)
    ok('control: a block in the Pi shelf\'s leg box reads as a clash, and not with the shelf left off',
       hits(blk, k3B) and not hits(blk, keep_outs('B', shelf=False)[1]), '')
    # control: the packer with B's keep-outs left off places a box inside them
    raw = pack(U, [], [])
    ext = BP.layout_ok([dict(e) for e in raw if e['x'] is not None], by)
    ok('control: packed without the keep-outs, some box lands in B\'s motors', ext is not None and any(hits(a, k3B) for a in ext.values()), '')
    return bad


def shelf_items(by, shelves):
    """(name, g, box) for each shelved box and its shelf: the drawn shelf's own outline and grams, or the 11-27 stand-in plate"""
    out = []
    for s_ in shelves:
        out.append((s_['key'], BP.mass_of(by[s_['key']]), tuple(s_['box'])))
        if s_.get('drawn'):
            import pi_shelf as PS
            out.append((s_['key'] + ' shelf', PS.M_SHELF, PS.SHELF_BOX))
        else:
            out.append((s_['key'] + ' shelf', M_SHELF, (s_['box'][0], s_['box'][1], -HW, HW, s_['shelf_z'], s_['shelf_z'] + SHELF_T)))
    return out


def drive_mass(U, ents, o, sp, shelves):
    """the mass that isn't a box (floor, motors, brackets or pods, shelves, wheels) and its balance point, in the planner's frame"""
    oo = OPTS[o]; extra = shelf_items({u['key']: u for u in U}, shelves)
    items = [it for it in spec_items(U, ents, o, extra)[0] if it[0].startswith(('floor', 'motor', 'bracket', 'pod')) or it[0].endswith('shelf')]
    items += [('wheel', sp['m_w'], (x, y, R_W)) for x, y in sp['wheels']]
    m = sum(g for _, g, _ in items); c = sum(g * np.asarray(q, float) for _, g, q in items) / m
    return dict(mass=float(m), x=float(c[0] + CAP[0] / 2), y=float(c[1]), z=float(c[2] - oo['belly']))


def solid_parts(o):
    o, corners = drive(o)
    P = []
    mot = [s for c in corners for s in c['motor']]; P.append(BP.part('Motors (his caliper; the plug drawn straight back, a guess)', 0x3d5f8f, 'fixed', wp(*mot)))
    P.append(BP.part('Wheels (his caliper)', 0x2b2b2b, 'fixed', wp(*[c['wheel'] for c in corners])))
    P.append(BP.part('Shafts', 0x8a8f94, 'fixed', wp(*[c['shaft'] for c in corners])))
    if o['inside']:
        P.append(BP.part('Brackets (the listing drawing)', 0xb9bfc5, 'fixed', wp(*[s for c in corners for s in c['bracket']])))
        import pi_shelf as PS
        P.append(BP.part('Pi shelf (to print)', 0x9c7bd0, 'fixed', PS.shelf()))
        import mule_floor as MFL
        P.append(BP.part('Mule floor (to print)', 0x8fa3b8, 'fixed', MFL.floor()))
    else:
        pods = [c['pod'][0].cut(ycyl(c['x'], o['centre'], POD_R - 2.0, -500, 500)) for c in corners]
        P.append(BP.part('Pods (printed, the Trainer\'s shape)', 0xb9bfc5, 'fixed', wp(*pods)))
    return P


def main(argv):
    UA = units(); COIN = next(u for u in UA if u['key'] == 'coins')
    U = [u for u in UA if u['key'] != 'coins']; UB = U + [COIN]; by = {u['key']: u for u in UB}
    L = {k: layout(U, k, coin=COIN) for k in OPTS}
    for k, r in L.items():
        print(f'{k}: {"all placed" if not r["left"] else "left out " + ", ".join(r["left"])}' +
              (f', balance {r["off"]:.1f} mm off the middle, {sum(1 for e in r["balanced"] if e.get("on"))} stacked' if r['balanced'] else '') +
              (f'; ballast: {r["ballast"]["coins"]} quarters, {r["ballast"]["before"]:.1f} -> {r["ballast"]["after"]:.1f} mm' if r.get('ballast') else ''))
    bad = check(UB, L)
    if argv[1:2] == ['check']:
        return bad
    specs, shelves = {}, {}
    for k, r in L.items():                                   # a box with no place rides on a shelf over one end (drive only)
        if r['left']:
            ents = [e for e in r['packed'] if e['x'] is not None]; k3 = keep_outs(k)[1]
            r['balanced'] = balance(U, ents, k3, hmax=tallest(fits(ents, by, k3)))[0]
            shelves[k] = []
            for key in r['left']:
                b, zs = shelf(U, r['balanced'], k3, key)
                shelves[k].append(dict(key=key, box=b, shelf_z=zs))
                print(f'{k}: {key} on a shelf {zs:.1f} over the floor underside, x {b[0]:.0f}..{b[1]:.0f}')
    for k, keys in SHELVED.items():                          # boxes on a drawn shelf (pi_shelf.py)
        import pi_shelf as PS
        shelves.setdefault(k, []).extend(dict(key=key, box=list(PS.PI_BOX), shelf_z=PS.DECK_Z0, r=PS.PI_R, drawn=True) for key in keys)
        print(f'{k}: {", ".join(keys)} on the drawn shelf, its bottom {PS.DECK_Z1:.1f} over the floor underside, x {PS.PI_BOX[0]:.1f}..{PS.PI_BOX[1]:.1f}')
    for k in list(OPTS) + list(DRIVE_ONLY):
        src = L.get(k, L['C'])
        specs[k] = spec(UB, src['balanced'], k, k, shelf_items(by, shelves.get(k, [])))
    for k, sp in specs.items():
        print(f"{k}: {sp['mass']:.0f} g, {sp['length']:.0f} x {sp['width']:.0f} x {sp['height']:.0f}, belly {sp['belly']:.1f}, "
              f"CoM {np.round(sp['com'], 1).tolist()}")
    pickle.dump(specs, open(os.path.join(OUT, 'mule_specs.pkl'), 'wb'))
    json.dump({k: r['balanced'] for k, r in L.items()}, open(os.path.join(OUT, 'mule_layout.json'), 'w'), default=float)   # mule_floor's check
    # the page
    meta = dict(cap=CAP, floor=FLOOR, pitch=PITCH, lattice=BP.lattice(), axles=AX, wheel=dict(R=R_W, TW=TW_W), opts={})
    for k, o in OPTS.items():
        _, corners = drive(k); k2, k3 = keep_outs(k)
        sp = specs.get(k)
        meta['opts'][k] = dict(name=o['name'], belly=o['belly'], fixed=solid_parts(k), keep=k3, presets=dict(balanced=L[k]['balanced'], packed=L[k]['packed']),
                               left=L[k]['left'], shelves=shelves.get(k, []), note=NOTES.get(k, ''), floor_drawn=o['inside'],
                               tyres=2 * max(c['y_wheel'] + TW_W / 2 for c in corners), track=2 * corners[0]['y_wheel'],
                               extra=drive_mass(UB, L[k]['balanced'], k, sp, shelves.get(k, [])) if sp else None,
                               sim=dict(mass=sp['mass'], com=[float(v) for v in sp['com']], height=sp['height'], belly=sp['belly']) if sp else None)
    meta['drive'] = json.load(open(DRIVE_JSON)) if os.path.isfile(DRIVE_JSON) else None
    meta['guesses'] = GUESSES
    meta['reading'] = READING
    html = open(os.path.join(HERE, 'mule_fit_view_template.html'), encoding='utf-8').read()
    html = html.replace('/*DATA*/', 'window.UNITS=' + json.dumps(UB) + ';window.META=' + json.dumps(meta, default=float) + ';')
    p = os.path.join(OUT, 'mule_fit_view.html'); open(p, 'w', encoding='utf-8').write(html)
    print('wrote %s (%.1f MB)' % (p, len(html) / 1e6))
    return bad


DRIVE_JSON = os.path.join(config.GAUGES_OUT, 'mule', 'mule.json')
READING = [   # the 2026-11-27 run (sim/gauges/mule.py), in words; the table under it is read from mule.json
    ('Fit', 'C holds all nine boxes (4 stacked, 117 mm tall). B has no place for the Pi box: the motors take both ends of the floor, so it '
            'needs a shelf over one end, which puts B at 143 mm tall. That holds even with no encoder length at all.'),
    ('C is better at', 'the step (31 mm against 21: its floor can sit 21 up, where the bracket fixes B at 10), a ridge (10 degrees against 5) '
                       'and the push (2 kg against 0: B rides up over the load at the higher grips).'),
    ('B is better at', 'landing on its wheels after a fall (0.61 of falls against 0.48). C lands upside down in about 45 % of falls and stays '
                       'there, wide and flat; B lands upside down in about 10 % and rolls on its side in about 20 %. C low reads like C (0.49), '
                       'so it is the width, not the belly.'),
    ('Even', 'the hills (55 up, 60 down for all three), the room to turn around (B 606, C 576 mm, inside the spread of the copies) and the tow '
             '(2.5-3 kg, inside the noise).'),
]


NOTES = {'B': 'The Pi box rides on its shelf (purple: pi_shelf.py) over the rear motors. The deck rests on the two rear steel brackets\' '
               'round tops; in front it stands on two leg boxes, one each side, screwed up from under the floor, the middle left open. '
               'The floor\'s holes start 7.5 from its front edge, so the packs (one each side, never stacked) end 1 mm short of the legs. '
               'The shelf leaves the robot about 6 mm tail-heavy; the quarter box, full (36 quarters, 228 g), on the front ESC box trims '
               'that to about 3. It is optional: add it only if the bench shows the tail-heaviness matters.'}
GUESSES = [   # 2026-11-29: what his caliper settled is marked "yours"; the 11-27 list is in git (7af71bb)
    ('Wheel', '67.5 across, 27 wide', 'Yours (67-68, 27). The listing\'s 65 is superseded.'),
    ('Motor', '46 face to the board\'s back, the plug 10.5 more: 56.5', 'Yours (A, B). The plug\'s width and where it sits on the board are drawn as a 14 mm stub in the middle: a guess.'),
    ('Plug direction', 'sideways: the wires leave the encoder board\'s edge', 'Your photos. Nothing has to turn in the 20 mm between the two motors\' plugs across.'),
    ('Shaft', '20 face to tip, 7 off centre', 'Yours (D 20). The 7 is the drawing\'s; your E (5) agrees if it was read to the knob round the shaft.'),
    ('Bracket (B)', '40 wide, about 1.5 plate, base 40 deep, 47 to the round end\'s top', 'Yours (bracket sheet). The plate\'s 1.5 is your "~". The motor bolts on with every screw.'),
    ('Wheel gap', '14 from the gearbox face to the wheel', 'Your "~14": an estimate. The bench check: wheel fully on, caliper it.'),
    ('Pi shelf (B)', 'deck on the rear brackets\' round tops (47), 1.5 over the gearboxes, 6.5 thick, no lips; two leg boxes 24 deep in front', 'Picked. The bracket\'s 47 and the gearbox centre 27 up are the listing drawing\'s: the bracket sheet\'s A, D, E, F.'),
    ('Floor holes', 'rows from 7.5 off the floor\'s front edge', 'Picked: the packs then end at 183.5, and the shelf\'s leg box fits behind them.'),
    ('Pi box overhang', '9.6 past the floor\'s rear edge, inside the wheels (13.6)', 'Picked: a shelf over the packs\' ends would cover their lids.'),
    ('Pi box screws', 'its M3 x 8 into 3.1 holes tapped in the deck, 6.2 deep', 'Your tested M3 tap (3.1) was 10 deep; 6.2 is shallower.'),
    ('Shelf feet', 'four M3 x 12 from under the floor into 3.1 tapped columns, 9.4 deep', 'The tested tap. Do you have M3 x 12?'),
    ('Pi box turned', 'USB-C and HDMI forward, USB-A to one side', 'Picked, so its power lead runs forward.'),
    ('Ballast (B)', 'the quarter box full: 36 quarters, 228 g, on the front ESC box', 'Optional (your call: a working model first). Each quarter is 5.67 g.'),
    ('Pod (C)', 'a tube 44 across, flange on the floor\'s edge', 'The Trainer\'s pod, not drawn for these motors yet.'),
    ('Axles', '20.1 and 229.9 along the floor (wheelbase 210)', 'Picked: the brackets flush with the floor\'s ends. C uses the same.'),
    ('C\'s floor', '21 over the ground', 'Picked: level with the gearboxes\' bottoms. B\'s is set by the bracket.'),
    ('Masses', 'motor 140, bracket 85, pod 20, floor 70 g', 'The motor table\'s 140; the steel bracket from the drawing\'s volume. The scale comes Wednesday.'),
    ('Motor power', '2S: 62 % of the 12 V stall torque and speed', 'The sim\'s 37 mm gearmotor (1.0 N m at the wheel, 330 rpm) scaled to 7.4 V. The table says 0.22 N m at the gearbox: the stall pull settles it.'),
]


if __name__ == '__main__':
    sys.exit(1 if main(sys.argv) else 0)
