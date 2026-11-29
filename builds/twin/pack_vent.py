"""A vented pack box: the tall through-peg box (pack_tall.py) with its long walls opened for heat, kept as strong as it can be (2026-11-20).

Zach: "optimize the box to let heat escape so that its not held close to parts ... there are ways to optimize the box for strength
while removing plastic. If this is made in a printable way that does not require supports it could be really useful for generating
boxes with better cooling. You should run the sim to check for the strength of the box vs the original ... Do not make a general drop
test model it as a screwed in part into a larger thing with the force going on to the larger shape. We wanna see how well the little
cowboy hangs on the horse".

The requirement. The robot (the horse) carries the box (the cowboy) screwed to its floor. When the robot lands, is kicked or stops
hard, the box and the pack in it are thrown against the screws, pegs and floor. The box must not crack and the nuts must not pull in
before the robot itself gives up, and it should let the pack's air out. What kills it: a wall or the floor cracking at a window, a
corner post tearing off, a nut crushing into the floor's 5.1 hole. The real test: the box screwed to the floor piece, the floor piece
screwed to something heavy (a board), dropped and kicked on each face, the same as the solid 11-15 box.

The hold (hold() below), what the box really sits in:
  the screws    the four head rings are clamped (the screw holds them every way: pretension down, the floor under them)
  the pegs      the two locating pegs bear sideways in their 5.1 holes (the four slimmer ones only after a slip: left free)
  the floor     the box's underside rests on the floor, which can push but never pull: contact, solved by releasing every node the
                floor would have to pull, and solving again until none is left
  the loads     the horse decelerating at 1 g in a direction: the box's own mass and the pack's, the pack pressing the face it is
                thrown against (the box floor, a long wall, an end wall), or, thrown up, the top pulling the corner posts through
                its four screws. Read as the g the horse can take before the printed wall reaches 25 MPa (PLA across its layers),
                and before a nut is pulled into its hole (346 N, pack_through.NUT_N).
Not a drop: no floor under the box hits anything; the robot's own deceleration is the input, and what a landing makes of it (60-300 g
on a hard floor without bumpers, a guess) is the robot's business, not the box's.

The windows: diamonds, corner up, so every edge leans 45 degrees and the walls print without supports either way up (they print
mouth down). Staggered on a pitch P, D across: struts (P - D) / sqrt 2 wide. Which to open: the soft kill of the unibody grower
(sim/gauges/unibody.py, after Mattheck 1992): solve the solid box, score each window by the most stress any landing puts where it
would be, and open the least loaded first. The sweep opens 25, 50, 75 % and all of them and solves each again.

    python builds/twin/pack_vent.py [h]        # the sweep at voxel h (0.75): writes builds/twin/out/pack_vent.json
    python builds/twin/pack_vent.py page       # the page from the json

Frame: pack_through.py's. * = picked.
"""
import json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import numpy as np
import cadquery as cq
import config
import pack_tall as PT          # sets the tall box's numbers on pack_through
T = PT.T
import drop_fem as D           # its voxelizer; puts sim/gauges on the path
import fem as FE
import part_boxes as BX
from peg_test import FLOOR

P, DIA = 10.0, 7.0              # * window pitch and diagonal: struts 2.1 wide, three voxels at 0.75
X_ROOM = T.OX - T.POST - 2.5    # * windows stop 2.5 short of the corner posts
Z_LO = FLOOR + T.BOT + 2.5      # * and 2.5 over the box floor's top
Z_HI = FLOOR + T.RIM - BX.LEAD - 3.0   # * and 3 under the rim's lead-in
SIGMA = D.SIGMA                 # 25 MPa
G1 = D.G                        # N per g at 1 g
PACK_G, TOP_G = D.PACK_G, D.TOP_G
NUT_N = T.NUT_N
JSON = os.path.join(config.TWIN_OUT, 'pack_vent.json')
REUSE = False                   # warm starts + one multigrid per box: UNPROVEN 2026-11-20, a solid-box test ran past 30 min (old way ~15) and was stopped; False is the sweep's solves
SOLVER = 'mg'                   # 'amg': pyamg on the CPU (fem.Mesh.solve_amg), on trial 2026-11-20
SOLVES = []                     # CG steps per solve, for timing
MAXIT = 400                     # CG step cap per solve; every run on 2026-11-20 hit 400 somewhere


def sites():
    """every window: (side, x, z), staggered"""
    out = []
    half = DIA / 2
    for row in range(40):
        z = Z_LO + half + row * P / 2
        if z + half > Z_HI:
            break
        off = 0.0 if row % 2 == 0 else P / 2
        n = int((X_ROOM - half) // P) + 2
        for i in range(-n, n + 1):
            x = i * P + off
            if abs(x) + half <= X_ROOM:
                for s in (-1, 1):
                    out.append((s, x, z))
    return out


def diamond(s, x, z):
    y0 = s * (T.B_ / 2 - 1.0)
    h = DIA / 2
    pts = [cq.Vector(x - h, y0, z), cq.Vector(x, y0, z - h), cq.Vector(x + h, y0, z), cq.Vector(x, y0, z + h)]
    return cq.Solid.extrudeLinear(cq.Wire.makePolygon(pts + [pts[0]]), [], cq.Vector(0, s * (BX.T_W + 2.0), 0))


def vented(open_sites):
    B = T.box(T.SCREWS, skin=False)
    if not open_sites:
        return B
    C = cq.Workplane('XY').newObject([cq.Compound.makeCompound([diamond(*w) for w in open_sites])])
    return B.cut(C)


def open_area(open_sites):
    return len(open_sites) * DIA ** 2 / 2


def wall_area():
    return 2 * (2 * X_ROOM) * (Z_HI - Z_LO)


# ---------------------------------------------------------------- the hold
def hold(box, h=0.75, quiet=False):
    """the box screwed to a rigid floor; six decelerations of the horse. Returns a dict per case"""
    S, org = D.voxelize(box, h)
    depth = D.distance_transform_edt(S) * h - h / 2
    solid, share, mshare = FE.printed(np.where(S, -depth, 1.0), h)
    m = FE.Mesh(solid, share, h, org)
    mv = mshare[solid] * h ** 3 * FE.PLA
    box_g = mv.sum()
    X = m.X; z1 = X[:, 2].max(); zf = FLOOR + T.BOT
    A2, B2 = T.A_ / 2, T.B_ / 2
    near = lambda a, v: np.abs(a - v) <= h * 0.51
    W = lambda f: np.where(f(X))[0]
    floor_in = W(lambda X: near(X[:, 2], zf) & (np.abs(X[:, 0]) < A2) & (np.abs(X[:, 1]) < B2))
    bottom = W(lambda X: near(X[:, 2], FLOOR))
    pil = np.zeros(m.nn, bool)
    for x, y in T.corners():
        pil |= (np.hypot(X[:, 0] - x, X[:, 1] - y) < T.PILOT / 2 + h) & (X[:, 2] > z1 - (T.TOP_L - 3.0))
    pilot = np.where(pil)[0]
    rings = []
    for x, y in T.SCREWS:
        rings.append(np.where((np.hypot(X[:, 0] - x, X[:, 1] - y) < T.HEAD_D / 2 + 0.2) & near(X[:, 2], FLOOR + T.LIP))[0])
    head = np.concatenate(rings)
    loc, _ = T.located(T.SCREWS)
    pegs = np.concatenate([np.where((np.hypot(X[:, 0] - x, X[:, 1] - y) < 2.6) & (X[:, 2] < FLOOR - 0.2))[0] for x, y in loc])
    zpk = (X[:, 2] > zf + 1) & (X[:, 2] < zf + T.PACK[2] - 1)
    # the pack presses on each wall's real inner face: the first node plane past the nominal room with most of the face's
    # nodes. Was near(B2), which at h 0.6 hit 76 stray nodes on -y (the face rounds one step out) and read a false weak
    # spot; the same nodes as before at h 0.75 (2026-11-20, check_failures C29)
    def face(ax, s, half, mask):
        a = s * X[:, ax]; cand = mask & (a >= half - h) & (a <= half + 2 * h)
        q = np.round(a / (0.01 * h)).astype(int)
        pl, cnt = np.unique(q[cand], return_counts=True)
        return np.where(cand & (q == pl[cnt >= 0.3 * cnt.max()].min()))[0]
    wall = {('y', s): face(1, s, B2, (np.abs(X[:, 0]) < A2) & zpk) for s in (-1, 1)}
    wall.update({('x', s): face(0, s, A2, (np.abs(X[:, 1]) < B2) & zpk) for s in (-1, 1)})
    body = np.zeros(m.nn); np.add.at(body, m.enode.ravel(), np.repeat(mv / 8, 8))
    dofs = lambda ix, comps: np.concatenate([3 * ix + c for c in comps])
    base = np.unique(np.concatenate([dofs(head, (0, 1, 2)), dofs(pegs, (0, 1))]))
    # (name, the inertial pull on the box (opposite the horse's deceleration), where the pack presses, extra mass on it)
    cases = [('landing upright', (0, 0, -1), floor_in, 0.0), ('thrown up (upside down)', (0, 0, 1), pilot, TOP_G),
             ('kicked from -y', (0, 1, 0), wall[('y', 1)], 0.0), ('kicked from +y', (0, -1, 0), wall[('y', -1)], 0.0),
             ('stopped going +x', (1, 0, 0), wall[('x', 1)], 0.0), ('stopped going -x', (-1, 0, 0), wall[('x', -1)], 0.0)]
    out = {}
    c = m.centres()
    env = np.zeros(m.ne)
    fields = {}
    for name, d, pk, extra in cases:
        d = np.asarray(d, float)
        L = body[:, None] * G1 * d[None, :]
        L[pk] += (PACK_G + extra) * G1 * d / len(pk)
        touching = bottom.copy(); u = None
        for it in range(30):                                # contact: the floor pushes, never pulls; nothing sinks into it
            fixed = np.unique(np.concatenate([base, 3 * touching + 2]))
            # each pass starts from the last one's answer and reuses the box's multigrid; rebuilt when it slows (2026-11-20)
            if SOLVER == 'amg':
                u, its = m.solve_amg(L[:, :, None], fixed, maxit=MAXIT, x0=u if REUSE else None, reuse=getattr(m, '_amg', None) is not None and REUSE)
            else:
                u, its = m.solve_mg(L[:, :, None], fixed, maxit=MAXIT, x0=u if REUSE else None, reuse=getattr(m, '_mg', None) is not None and REUSE)
            if its > 60:
                m._mg = m._amg = None
            SOLVES.append(its)
            R = (m.Ks @ u[:, :, 0].reshape(-1)).reshape(-1, 3) - L   # reactions at held dofs (~0 elsewhere)
            on = np.isin(bottom, touching)
            keep = bottom[(on & (R[bottom, 2] >= -1e-9)) | (~on & (u[bottom, 2, 0] < -1e-9))]
            if len(keep) == len(touching) and np.array_equal(np.sort(keep), np.sort(touching)):
                break
            touching = keep
        s = m.smooth(m.stress(u))[:, 0]
        env = np.maximum(env, s)
        fields[name] = s
        k = np.argsort(-s)
        spots = []
        for i in k:
            if all(np.linalg.norm(c[i] - q) > 8.0 for q, _ in spots):
                spots.append((c[i], s[i]))
            if len(spots) == 3:
                break
        # a ring's reaction pointing down (-z) means the screw is holding the box down: the nut is being pulled up into its hole
        worst_pull = max(0.0, max(-float(R[r, 2].sum()) for r in rings))
        out[name] = dict(peak=float(s[k[0]]), g_crack=SIGMA / float(s[k[0]]), where=T_where(spots[0][0]),
                         spots=[(list(map(float, p)), float(v), T_where(p)) for p, v in spots],
                         screw_N_per_g=[float(-R[r, 2].sum()) for r in rings], g_nut=(NUT_N / worst_pull) if worst_pull > 1e-9 else float('inf'),
                         floor_N_per_g=float(R[touching, 2].sum()), peg_N_per_g=float(np.linalg.norm(R[pegs, :2].sum(0))),
                         contact_left=int(len(touching)), contact_iters=it + 1, final_its=int(its))
        if not quiet:
            o = out[name]
            print('  %-24s %5.0f g to crack at %-28s nut pulled in at %6.0f g; screws %s N/g, floor %.1f N/g, pegs %.1f N/g (%d contact passes)' %
                  (name, o['g_crack'], o['where'], o['g_nut'], ' '.join('%.2f' % v for v in o['screw_N_per_g']), o['floor_N_per_g'], o['peg_N_per_g'], o['contact_iters']))
    return out, dict(box_g=float(box_g), m=m, c=c, env=env, fields=fields)


def T_where(p):
    x, y, z = abs(p[0]), abs(p[1]), p[2]
    zf = FLOOR + T.BOT
    if z < FLOOR:
        return 'peg'
    if x > T.OX - T.POST - 0.3 and y > T.B_ / 2 + 0.3:
        return 'corner post' + (' foot' if z < FLOOR + 4 else ' top' if z > FLOOR + T.RIM - 12 else '')
    if z < zf + 0.5:
        return 'box floor' + (' by a screw' if min(np.hypot(x - 60, y - 7.5), 99) < 6 else '')
    if x > T.A_ / 2 - 0.5:
        return 'end wall' + (' by the slot' if abs(p[1]) > 2 else '')
    if y > T.B_ / 2 - 0.5 and abs(x) <= X_ROOM and Z_LO <= z <= Z_HI:
        return 'long wall, window zone'
    return 'long wall'


def scores(info, util, open_candidates):
    util = np.asarray(util)
    """each window's score: the most stress (per g, the worst landing) any voxel inside it carries in the solid box"""
    c = info['c']
    sc = []
    for s, x, z in open_candidates:
        inside = (np.sign(c[:, 1]) == s) & (np.abs(c[:, 1]) > T.B_ / 2 - 0.3) & (np.abs(c[:, 0] - x) + np.abs(c[:, 2] - z) <= DIA / 2 + 0.75)
        sc.append(float(util[inside].max()) if inside.any() else 0.0)
    return np.array(sc)


def sweep(h=0.75):
    W = sites()
    res = dict(h=h, P=P, DIA=DIA, n_sites=len(W), wall_area=wall_area(), designs=[])
    t = time.time()
    print('solid (the tall box as drawn), h %.2f' % h)
    out, info = hold(vented([]), h)
    res['designs'].append(dict(name='solid', open=[], frac=0.0, area=0.0, box_g=info['box_g'], cases=out))
    sc = scores(info, info['env'], W)
    order = np.argsort(sc)
    print('  (%.0f s) window scores, MPa per g: least %.3f, median %.3f, most %.3f' % (time.time() - t, sc.min(), np.median(sc), sc.max()))
    res['scores'] = [(list(map(float, W[i])), float(sc[i])) for i in range(len(W))]
    for frac in (0.25, 0.5, 0.75, 1.0):
        n = int(round(frac * len(W)))
        sel = [W[i] for i in order[:n]]
        name = 'all windows' if frac == 1.0 else 'least-loaded %d %%' % int(frac * 100)
        print('%s: %d of %d windows, %.0f mm2 open (%.0f %% of the long walls)' % (name, n, len(W), open_area(sel), 100 * open_area(sel) / wall_area()))
        o, inf = hold(vented(sel), h)
        res['designs'].append(dict(name=name, open=[list(map(float, w)) for w in sel], frac=frac, area=open_area(sel), box_g=inf['box_g'], cases=o))
        json.dump(res, open(JSON, 'w'), indent=1)
        print('  (%.0f s)' % (time.time() - t))
    json.dump(res, open(JSON, 'w'), indent=1)
    return res


def control(h=0.75):
    """the hold's negative control: the solid box with a 1 mm slit along its +y long wall, low down, between the posts.
    Kicked from -y, the pack presses the slit wall: it must read weaker than the solid box. Kicked from +y, the pack presses
    the other wall: it must read the same (within 10 %), so the hold finds the slit where it is, not everywhere.
    (Fixed 2026-11-20: the first version wanted both kicks weaker; the +y kick read 64 against 66, as it should.)"""
    from peg_test import rect
    slit = rect(-X_ROOM, X_ROOM, T.B_ / 2 - 1.0, T.B_ / 2 + BX.T_W + 1.0, Z_LO, Z_LO + 1.0)
    print('control: a 1 mm slit along the +y wall, %.0f long, at z %.1f' % (2 * X_ROOM, Z_LO))
    o, _ = hold(vented([]).cut(slit), h)
    base = json.load(open(JSON))['designs'][0]['cases']
    a, b = 'kicked from -y', 'kicked from +y'
    weaker = o[a]['g_crack'] < 0.9 * base[a]['g_crack']
    same = abs(o[b]['g_crack'] / base[b]['g_crack'] - 1) < 0.1
    print('  %-18s (pack on the slit wall)  solid %5.0f g, slit %5.0f g  %s' % (a, base[a]['g_crack'], o[a]['g_crack'], 'weaker: PASS' if weaker else 'NOT WEAKER: FAIL'))
    print('  %-18s (pack on the other wall) solid %5.0f g, slit %5.0f g  %s' % (b, base[b]['g_crack'], o[b]['g_crack'], 'same: PASS' if same else 'CHANGED: FAIL'))
    return weaker and same



NAMES = {'landing upright': 'Landing', 'thrown up (upside down)': 'Thrown up', 'kicked from -y': 'Side hit (+y wall)',
         'kicked from +y': 'Side hit (-y wall)', 'stopped going +x': 'Stop (+x end)', 'stopped going -x': 'Stop (-x end)'}
DIRS = {'landing upright': (0, 0, -1), 'thrown up (upside down)': (0, 0, 1), 'kicked from -y': (0, 1, 0),
        'kicked from +y': (0, -1, 0), 'stopped going +x': (1, 0, 0), 'stopped going -x': (-1, 0, 0)}


def view(meta_extra, h=0.75):
    """the stress page: every surface voxel of each box, coloured per case by the g it takes to crack there.
    Reads out/pack_vent_fields.npz and .json (written by a hold run that keeps info['fields'])"""
    import base64
    F = np.load(os.path.join(config.TWIN_OUT, 'pack_vent_fields.npz'))
    summ = json.load(open(os.path.join(config.TWIN_OUT, 'pack_vent_fields.json')))
    des = {}
    for name in summ:
        key = name.replace(' ', '_').replace('%', 'pc')
        c = F[key + '__c'].astype(float)
        o = c.min(0) - h / 2
        ijk = np.rint((c - o) / h - 0.5).astype(int)
        occ = np.zeros(ijk.max(0) + 3, bool); occ[tuple((ijk + 1).T)] = True
        surf = np.zeros(len(c), bool)
        for ax in range(3):
            for d in (-1, 1):
                q = ijk + 1; q[:, ax] += d
                surf |= ~occ[tuple(q.T)]
        val = {}
        for case in DIRS:
            sv = F[key + '__' + case.replace(' ', '_')][surf].astype(float)
            g = SIGMA / np.maximum(sv, 1e-9)
            q = np.clip((np.log(g) - np.log(40)) / (np.log(1000) - np.log(40)), 0, 1) * 255
            val[case] = base64.b64encode(np.rint(q).astype(np.uint8).tobytes()).decode()
        des[name] = dict(o=list(map(float, o)), h=h, ijk=base64.b64encode(ijk[surf].astype(np.uint16).tobytes()).decode(), val=val)
    meta = dict(names=NAMES, cases=list(DIRS), dirs=DIRS, table=summ, zf=FLOOR + T.BOT, B2=T.B_ / 2, screws=[list(p) for p in T.SCREWS])
    meta.update(meta_extra)
    html = open(os.path.join(HERE, 'pack_vent_view_template.html'), encoding='utf-8').read()
    html = html.replace('/*DATA*/', 'window.META=' + json.dumps(meta) + ';window.DES=' + json.dumps(des) + ';')
    out = os.path.join(config.TWIN_OUT, 'pack_vent_view.html')
    open(out, 'w', encoding='utf-8').write(html)
    return out


if __name__ == '__main__':
    h = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1][0].isdigit() else 0.75
    if 'control' in sys.argv[1:]:
        sys.exit(0 if control(h) else 1)
    sweep(h)
