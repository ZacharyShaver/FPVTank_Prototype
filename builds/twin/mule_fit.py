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
# the drive, from the listing (sim/gauges/SHOPPING.md) unless marked * (a guess)
R_W, TW_W = 32.5, 27.0                         # wheel 65 across, 27 wide (listing)
GB_D, GB_L = 37.0, 22.0                        # gearbox: 37 face (his caliper), 22 long for the ~320 rpm ratio (listing; his 176's is 24)
CAN_D, CAN_L = 33.0, 22.8                      # motor can: 33 (his), 22.8 behind the gearbox (listing)
ENC_D, ENC_L = 32.0, 10.0                      # * the encoder board and its plug behind the can: his A and B, to measure
SHAFT_D, SHAFT_L, SHAFT_OFF = 6.0, 21.0, 7.0   # shaft 6 (his), 21 from the face to the tip, 7 off the gearbox's centre (listing)
CENTRE_UP = 27.0                               # bracket: the gearbox centre over the base (its shaft holes at 20 and 34: the shaft 7 off)
BR_T, BR_W = 3.2, 40.2                         # bracket plate and width (listing)
BR_D, BR_H = 34.0, 52.0                        # * the bracket's base depth (holes 24.2 apart) and face height
WHEEL_GAP = 3.0                                # * from the bracket's face (B) or the pod's lip (C) to the wheel's inner face
POD_R, POD_LIP, POD_GAP = 22.0, 2.5, 3.0       # C: the Trainer's pod tube (OD 44), its lip, the floor's edge to the encoder end*
AX = (BR_W / 2, CAP[0] - BR_W / 2)             # * axles 20.1 and 229.9: the brackets flush with the floor's ends; C on the same axles
M_MOTOR, M_BRACKET, M_POD, M_FLOOR = 205.0, 40.0, 20.0, 70.0   # * g: the sim's 37 mm gearmotor; steel L; a printed pod; the 2.6 plate
SHELF_T, M_SHELF = 2.6, 30.0                   # * a shelf for a box with no place (B's Pi box): drive sim only, not drawn
V_2S = 7.4 / 12.0                              # * 2S on 12 V motors: stall torque and no-load speed both scale with the voltage
MOTOR_L = GB_L + CAN_L + ENC_L                 # 54.8, the gearbox face to the encoder end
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
                y_wheel0 = face + WHEEL_GAP
            else:
                y_enc = HW + POD_GAP                                  # the encoder end, just outside the floor's edge
                y_gb = y_enc + MOTOR_L
                inward = -1
                c['pod'] = [ycyl(ax, o['centre'], POD_R, s * HW, s * (y_gb + POD_LIP))]
                y_wheel0 = y_gb + POD_LIP + WHEEL_GAP
            segs, y = [], y_gb
            for d, L in ((GB_D, GB_L), (CAN_D, CAN_L), (ENC_D, ENC_L)):
                segs.append(ycyl(ax, o['centre'], d / 2, s * y, s * (y + inward * L))); y += inward * L
            c['motor'] = segs
            c['y_gb'], c['y_end'] = y_gb, y                           # the gearbox face and the encoder end (unsigned)
            c['shaft'] = ycyl(ax, o['axle'], SHAFT_D / 2, s * y_gb, s * (y_gb + SHAFT_L))
            c['wheel'] = ycyl(ax, o['axle'], R_W, s * y_wheel0, s * (y_wheel0 + TW_W))
            c['y_wheel'] = y_wheel0 + TW_W / 2
            corners.append(c)
    return o, corners


def keep_outs(o):
    """B's motors and brackets inside the floor: (2D on the floor, 3D boxes). C has none inside"""
    o, corners = drive(o)
    k2, k3 = [], []
    if not o['inside']:
        return k2, k3
    for c in corners:
        s, ax = c['s'], c['x']
        y0, y1 = sorted((s * c['y_end'], s * HW))
        k2.append((ax - BR_W / 2, ax + BR_W / 2, y0, y1))
        k3.append((ax - BR_W / 2, ax + BR_W / 2, y0, y1, FLOOR, max(FLOOR + BR_H, o['centre'] + GB_D / 2)))
    return k2, k3


def units():
    if os.path.isfile(UNITS_PKL) and all(os.path.getmtime(UNITS_PKL) > os.path.getmtime(os.path.join(HERE, f))
                                         for f in os.listdir(HERE) if f.endswith('.py') and f != 'mule_fit.py'):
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


def balance(U, start, k3, hmax=1e9, iters=4000, seed=1):
    """hill-climb the boxes' balance toward the middle between the axles, keeping a move only if everything still fits (the
    planner's balance_search, without the quarter box)"""
    rng = random.Random(seed); by = {u['key']: u for u in U}; target = (sum(AX) / 2, 0.0)
    cur = [dict(key=e['key'], i=e['i'], x=e['x'], y=e['y'], r=e['r'], on=e.get('on')) for e in start if e.get('x') is not None]
    assert fits(cur, by, k3) is not None, 'the start layout does not fit'
    dist = lambda ents: (lambda c: np.hypot(c[0] - target[0], c[1] - target[1]))(BP.com(ents, U))
    best = dist(cur); nx, ny = int(CAP[0] / PITCH) + 2, int(CAP[1] / PITCH) + 2
    for _ in range(iters):
        new = copy.deepcopy(cur); e = rng.choice(new); eid = '%s-%d' % (e['key'], e['i'])
        riders = [q for q in new if q.get('on') == eid]; mv = rng.random()
        if mv < 0.55:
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
        ext = fits(new, by, k3)
        if ext is None or tallest(ext) > hmax + 0.01:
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
                    if a:
                        key = (sx * (a[0] if sx > 0 else a[1]), sy * (a[2] if sy > 0 else a[3]))
                        if best is None or key < best[0]:
                            best = (key, a, x, y, r)
        if best is None:
            out.append(dict(key=u['key'], i=i, x=None, y=None, r=0, u=u)); continue
        placed.append(best[1]); out.append(dict(key=u['key'], i=i, x=best[2], y=best[3], r=best[4], u=u, floor=best[1]))
    placed3d = [(o['floor'][0], o['floor'][1], o['floor'][2], o['floor'][3], FLOOR, o['u']['h']) for o in out if o['x'] is not None] + list(k3)
    used = []
    for o in out:
        if o['x'] is not None:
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


def layout(U, o, seeds=12):
    k2, k3 = keep_outs(o); by = {u['key']: u for u in U}
    packed = pack_search(U, k2, k3)
    left = [p for p in packed if p['x'] is None]
    if left:
        return dict(packed=packed, left=[p['key'] for p in left], balanced=None)
    h0 = tallest(fits(packed, by, k3))
    runs = [balance(U, packed, k3, hmax=h0, seed=s) for s in range(1, seeds + 1)]
    ents, d = min(runs, key=lambda r: r[1])
    return dict(packed=packed, left=[], balanced=ents, off=d, tallest=h0)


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
        items.append((n, BP.mass_of(u), T(((a[0] + a[1]) / 2, (a[2] + a[3]) / 2, a[4] + 0.4 * (a[5] - a[4])))))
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
    sp = RB.spec(name, hulls, M, G, I, axles, R_W, TW=TW_W, notes=[o['name'], 'listing drive, 2S', f'belly {o["belly"]:.1f}'])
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
                ok(f'{k}: the two motors across clear each other', c['y_end'] > 0.5, f'encoder end {c["y_end"]:.2f} off the centre line')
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
    # controls: a box put on a motor reads as a clash in B, and the same spot is free in C (no motors inside)
    k3B = keep_outs('B')[1]
    u = by['esc']; ent = [dict(key='esc', i=0, x=AX[0] + 30.0, y=0.5 * (HW + drive('B')[1][0]['y_end']), r=0, on=None)]
    snapB = fits(ent, by, k3B); snapC = fits(ent, by, keep_outs('C')[1])
    ok('control: an ESC box set on B\'s front motor reads as a clash', snapB is None, '')
    ok('control: the same ESC box in C fits (no motors inside)', snapC is not None, '')
    # control: the packer with B's keep-outs left off places a box inside them
    raw = pack(U, [], [])
    ext = BP.layout_ok([dict(e) for e in raw if e['x'] is not None], by)
    ok('control: packed without the keep-outs, some box lands in B\'s motors', ext is not None and any(hits(a, k3B) for a in ext.values()), '')
    return bad


def drive_mass(U, ents, o, sp, shelves):
    """the mass that isn't a box (floor, motors, brackets or pods, shelves, wheels) and its balance point, in the planner's frame"""
    oo = OPTS[o]; extra = [(s_['key'] + ' shelf', M_SHELF, (s_['box'][0], s_['box'][1], -HW, HW, s_['shelf_z'], s_['shelf_z'] + SHELF_T)) for s_ in shelves]
    items = [it for it in spec_items(U, ents, o, extra)[0] if it[0].startswith(('floor', 'motor', 'bracket', 'pod')) or it[0].endswith('shelf')]
    items += [('wheel', sp['m_w'], (x, y, R_W)) for x, y in sp['wheels']]
    m = sum(g for _, g, _ in items); c = sum(g * np.asarray(q, float) for _, g, q in items) / m
    return dict(mass=float(m), x=float(c[0] + CAP[0] / 2), y=float(c[1]), z=float(c[2] - oo['belly']))


def solid_parts(o):
    o, corners = drive(o)
    P = []
    mot = [s for c in corners for s in c['motor']]; P.append(BP.part('Motors (listing; encoder end a guess)', 0x3d5f8f, 'fixed', wp(*mot)))
    P.append(BP.part('Wheels (listing)', 0x2b2b2b, 'fixed', wp(*[c['wheel'] for c in corners])))
    P.append(BP.part('Shafts', 0x8a8f94, 'fixed', wp(*[c['shaft'] for c in corners])))
    if o['inside']:
        P.append(BP.part('Brackets (listing; base depth a guess)', 0xb9bfc5, 'fixed', wp(*[s for c in corners for s in c['bracket']])))
    else:
        pods = [c['pod'][0].cut(ycyl(c['x'], o['centre'], POD_R - 2.0, -500, 500)) for c in corners]
        P.append(BP.part('Pods (printed, the Trainer\'s shape)', 0xb9bfc5, 'fixed', wp(*pods)))
    return P


def main(argv):
    U = [u for u in units() if u['key'] != 'coins']; by = {u['key']: u for u in U}
    L = {k: layout(U, k) for k in OPTS}
    for k, r in L.items():
        print(f'{k}: {"all placed" if not r["left"] else "left out " + ", ".join(r["left"])}' +
              (f', balance {r["off"]:.1f} mm off the middle, {sum(1 for e in r["balanced"] if e.get("on"))} stacked' if r['balanced'] else ''))
    bad = check(U, L)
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
    for k in list(OPTS) + list(DRIVE_ONLY):
        src = L.get(k, L['C'])
        extra = [(s_['key'], BP.mass_of(by[s_['key']]), s_['box']) for s_ in shelves.get(k, [])] +                 [(s_['key'] + ' shelf', M_SHELF, (s_['box'][0], s_['box'][1], -HW, HW, s_['shelf_z'], s_['shelf_z'] + SHELF_T)) for s_ in shelves.get(k, [])]
        specs[k] = spec(U, src['balanced'], k, k, extra)
    for k, sp in specs.items():
        print(f"{k}: {sp['mass']:.0f} g, {sp['length']:.0f} x {sp['width']:.0f} x {sp['height']:.0f}, belly {sp['belly']:.1f}, "
              f"CoM {np.round(sp['com'], 1).tolist()}")
    pickle.dump(specs, open(os.path.join(OUT, 'mule_specs.pkl'), 'wb'))
    # the page
    meta = dict(cap=CAP, floor=FLOOR, pitch=PITCH, lattice=BP.lattice(), axles=AX, wheel=dict(R=R_W, TW=TW_W), opts={})
    for k, o in OPTS.items():
        _, corners = drive(k); k2, k3 = keep_outs(k)
        sp = specs.get(k)
        meta['opts'][k] = dict(name=o['name'], belly=o['belly'], fixed=solid_parts(k), keep=k3, presets=dict(balanced=L[k]['balanced'], packed=L[k]['packed']),
                               left=L[k]['left'], shelves=shelves.get(k, []),
                               tyres=2 * max(c['y_wheel'] + TW_W / 2 for c in corners), track=2 * corners[0]['y_wheel'],
                               extra=drive_mass(U, L[k]['balanced'], k, sp, shelves.get(k, [])) if sp else None,
                               sim=dict(mass=sp['mass'], com=[float(v) for v in sp['com']], height=sp['height'], belly=sp['belly']) if sp else None)
    meta['drive'] = json.load(open(DRIVE_JSON)) if os.path.isfile(DRIVE_JSON) else None
    meta['guesses'] = GUESSES
    meta['reading'] = READING
    html = open(os.path.join(HERE, 'mule_fit_view_template.html'), encoding='utf-8').read()
    html = html.replace('/*DATA*/', 'window.UNITS=' + json.dumps(U) + ';window.META=' + json.dumps(meta, default=float) + ';')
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


GUESSES = [
    ('Wheel', '65 across, 27 wide', 'The listing. Arrives tomorrow: caliper it, and where its hub sits on the shaft.'),
    ('Gearbox', '37 face, 22 long', 'Your 37; 22 is the listing for the 330 ratio (your 176 is 24).'),
    ('Motor can', '33 across, 22.8 long', 'Your 33; the length is the listing\'s.'),
    ('Encoder and plug', '10 behind the can', 'A guess: your A and B tonight. In B it sets the gap between the two motors across.'),
    ('Bracket (B)', '40.2 wide, 3.2 plate, base 34 deep, face 52 tall', 'Width and plate from the listing; depth and height guessed. Arrives tomorrow.'),
    ('Wheel gap', '3 from the bracket or pod to the wheel', 'A guess: the coupling sets it.'),
    ('Pod (C)', 'a tube 44 across, flange on the floor\'s edge', 'The Trainer\'s pod, not drawn for these motors yet.'),
    ('Axles', '20.1 and 229.9 along the floor (wheelbase 210)', 'Picked: the brackets flush with the floor\'s ends. C uses the same.'),
    ('C\'s floor', '21 over the ground', 'Picked: level with the gearboxes\' bottoms. B\'s is set by the bracket: 9.9.'),
    ('Masses', 'motor 205, bracket 40, pod 20, floor 70 g', 'Guesses. Weigh your 176 motor tonight; the boxes are the slicer\'s grams and guessed parts.'),
    ('Motor power', '2S: 62 % of the 12 V stall torque and speed', 'The sim\'s 37 mm gearmotor (1.0 N m at the wheel, 330 rpm: datasheet guesses) scaled to 7.4 V.'),
]


if __name__ == '__main__':
    sys.exit(1 if main(sys.argv) else 0)
