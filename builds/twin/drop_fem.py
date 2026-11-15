"""Where does the corner-plate pack box break when it's dropped with the pack in? (2026-11-15)

Zach: "do a drop test of that lmao with pressure on to see where that will break". The real test is his drop; this ranks
the spots to watch and says how hard a landing each takes, so his drop can check the ranking.

The box (pack_corners.box()) as voxels of printed PLA (sim/gauges/fem.py: walls at PLA's modulus, infill a share), held where
the floor holds it, loaded by the pack and its own mass decelerating at 1 g; the stress scales with the landing's g. Four
landings, the way the robot is moving when the floor stops it:
  upright     the pack presses the box floor; the floor under it pushes back (contact, z only) and the four screws hold
  upside down the pack presses the top, so the top's four screws pull the posts up; the box hangs from its four plates
  side (y)    the pack presses a long wall; the box held at its plates' screws, the floor under it in z
  end (x)     the pack presses the end wall with its lead slot; held the same way
Each reads the worst spot (von Mises, 3 x 3 x 3 voxel average) and the g at which it reaches SIGMA (PLA across its layers,
sim/gauges/unibody.py's number). Not modelled: the screws slipping in their 1.05 of play, the top piece itself, the nuts.

    python builds/twin/drop_fem.py [h]      # voxel edge, mm (default 0.75)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools')); sys.path.insert(0, HERE)
import config
sys.path.insert(sys.path.index(HERE) + 1, config.GAUGES)        # sim/gauges/ right behind this folder, as before
import numpy as np
from scipy.ndimage import distance_transform_edt
import fem as FE
import pack_corners as PC
import pack_stack as PS
from peg_test import FLOOR

PACK_G = 300.0          # * the pack's mass, g: not weighed (L27's guess). Stress scales with it
TOP_G = 13.0            # the top piece (12.9 cm3 of PLA at its print's fill, about)
SIGMA = 25.0            # MPa: PLA across its layers (unibody.SIGMA_ULT)
G = 9.81e-3             # N per g of mass at 1 g


def voxelize(w, h):
    """a cadquery solid -> bool grid (column ray parity), its origin (first voxel's centre)"""
    vs, ts = w.val().tessellate(0.02, 0.2)
    V = np.array([[v.x, v.y, v.z] for v in vs]); T = V[np.array(ts)]
    lo, hi = V.min(0), V.max(0)
    n = np.ceil((hi - lo) / h).astype(int) + 2
    org = lo - h + h / 2
    xs = org[0] + h * np.arange(n[0]); ys = org[1] + h * np.arange(n[1]); zs = org[2] + h * np.arange(n[2])
    hits = {}
    for t in T:
        a, b, c = t
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-12:
            continue
        i0, i1 = np.searchsorted(xs, min(a[0], b[0], c[0])), np.searchsorted(xs, max(a[0], b[0], c[0]))
        j0, j1 = np.searchsorted(ys, min(a[1], b[1], c[1])), np.searchsorted(ys, max(a[1], b[1], c[1]))
        if i1 <= i0 or j1 <= j0:
            continue
        X, Y = np.meshgrid(xs[i0:i1] + 1.1e-5, ys[j0:j1] + 1.3e-5, indexing='ij')
        u = ((b[0] - X) * (c[1] - Y) - (c[0] - X) * (b[1] - Y)) / d
        v = ((c[0] - X) * (a[1] - Y) - (a[0] - X) * (c[1] - Y)) / d
        m = (u >= 0) & (v >= 0) & (1 - u - v >= 0)
        z = u * a[2] + v * b[2] + (1 - u - v) * c[2]
        for i, j, zz in zip(*np.where(m), z[m]):
            hits.setdefault((i0 + i, j0 + j), []).append(zz)
    S = np.zeros(n, bool)
    for (i, j), zl in hits.items():
        zl = np.sort(zl)
        for k in range(0, len(zl) - 1, 2):
            S[i, j, (zs > zl[k]) & (zs < zl[k + 1])] = True
    return S, org


def nodes_where(m, f):
    return np.where(f(m.X))[0]


def main(h=0.75):
    return run(PC.box(), PC.nodes(), FLOOR + PC.PLATE_T, PC.BOT, h)


def run(box, heads, seat, bot, h=0.75, quiet=False, geo=PC):
    """box: the solid; heads: the floor screws' (x, y); seat: the z the heads bear on; bot: the box floor's thickness"""
    S, org = voxelize(box, h)
    depth = distance_transform_edt(S) * h - h / 2
    solid, share, mshare = FE.printed(np.where(S, -depth, 1.0), h)
    m = FE.Mesh(solid, share, h, org)
    vol = mshare[solid].sum() * h ** 3; box_g = vol * FE.PLA
    print('box: %d voxels of %.2f mm, %d nodes; %.1f g printed (the slicer says the box + top 59 g)' % (m.ne, h, m.nn, box_g))
    X = m.X; z0 = FLOOR; z1 = X[:, 2].max(); zf = FLOOR + bot
    A2, B2 = geo.A_ / 2, geo.B_ / 2
    near = lambda a, v: np.abs(a - v) <= h * 0.51
    # where things act
    floor_in = nodes_where(m, lambda X: near(X[:, 2], zf) & (np.abs(X[:, 0]) < A2) & (np.abs(X[:, 1]) < B2))
    bottom = nodes_where(m, lambda X: near(X[:, 2], z0))
    pil = np.zeros(m.nn, bool)
    for x, y in geo.corners():
        r = np.hypot(X[:, 0] - x, X[:, 1] - y); pil |= (r < geo.PILOT / 2 + h) & (X[:, 2] > z1 - (geo.TOP_L - 3.0))
    pilot = np.where(pil)[0]
    hd = np.zeros(m.nn, bool)
    for x, y in heads:
        r = np.hypot(X[:, 0] - x, X[:, 1] - y); hd |= (r < geo.HEAD_D / 2 + 0.2) & near(X[:, 2], seat)
    head = np.where(hd)[0]
    zpk = (X[:, 2] > zf + 1) & (X[:, 2] < zf + geo.PACK[2] - 1)
    wall_y = nodes_where(m, lambda X: near(X[:, 1], B2) & (np.abs(X[:, 0]) < A2) & zpk)
    wall_x = nodes_where(m, lambda X: near(X[:, 0], A2) & (np.abs(X[:, 1]) < B2) & zpk)
    print('load nodes: box floor %d, posts\' threads %d, wall +y %d, wall +x %d; held: plate under the heads %d, bottom %d' %
          (len(floor_in), len(pilot), len(wall_y), len(wall_x), len(head), len(bottom)))
    # body force per node: each voxel's mass to its 8 nodes
    mv = mshare[solid] * h ** 3 * FE.PLA
    body = np.zeros(m.nn); np.add.at(body, m.enode.ravel(), np.repeat(mv / 8, 8))
    cases = []
    def dofs(ix, comps):
        return np.concatenate([3 * ix + c for c in comps])
    held_all = dofs(head, (0, 1, 2))
    # each case: (name, loads (nn,3), fixed dofs); loads at 1 g, N
    def case(name, direction, pack_nodes, extra, fixed):
        L = np.zeros((m.nn, 3)); d = np.asarray(direction, float)
        L += body[:, None] * G * d[None, :]
        if pack_nodes is not None:
            L[pack_nodes] += (PACK_G + extra) * G * d / len(pack_nodes)
        cases.append((name, L, fixed))
    case('upright: pack on the box floor', (0, 0, -1), floor_in, 0.0, np.unique(np.concatenate([held_all, 3 * bottom + 2])))
    case('upside down: the top pulls the posts', (0, 0, 1), pilot, TOP_G, held_all)
    case('side: pack on a long wall', (0, 1, 0), wall_y, 0.0, np.unique(np.concatenate([held_all, 3 * bottom + 2])))
    case('end: pack on the slotted end wall', (1, 0, 0), wall_x, 0.0, np.unique(np.concatenate([held_all, 3 * bottom + 2])))
    out = []
    for name, L, fixed in cases:
        u, it = m.solve_mg(L[:, :, None], fixed)
        s = m.smooth(m.stress(u))[:, 0]
        c = m.centres()
        k = np.argsort(-s)
        print('\n--- %s (%d iterations, residual %.1e)' % (name, it, m.resid))
        spots = []
        for i in k:
            p = c[i]
            if all(np.linalg.norm(p - q) > 8.0 for q, _ in spots):
                spots.append((p, s[i]))
            if len(spots) == 4:
                break
        for p, v in spots:
            print('  %6.2f MPa per g at (%6.1f, %5.1f, %5.1f)  %-34s -> %4.0f g to reach %.0f MPa' % (v, *p, where(p, bot, seat, geo), SIGMA / v, SIGMA))
        out.append((name, spots, c, s))
    return out


def where(p, bot=PC.BOT, seat=FLOOR + PC.PLATE_T, geo=PC):
    x, y, z = abs(p[0]), abs(p[1]), p[2]
    zf = FLOOR + bot
    if z < FLOOR + 0.2 and x < geo.A_ / 2 and y < geo.B_ / 2:
        return 'peg'
    if z < zf + 0.5 and x < geo.A_ / 2 and y < geo.B_ / 2 and seat < zf and min(np.hypot(x - 60, y - 7.5), np.hypot(x, y - 7.5)) < 5:
        return 'box floor round a screw'
    if z < FLOOR + geo.PLATE_T + 0.8 and (x > geo.OX or y > geo.OY + 0.3):
        return 'corner plate' + (' at its root' if (x < geo.OX + 1.5 and y < geo.OY + 7) else '')
    if x > geo.OX - geo.POST - 0.3 and y > geo.B_ / 2 + 0.3:
        return 'corner post' + (' foot' if z < FLOOR + geo.PLATE_T + 4 else ' top' if z > FLOOR + geo.RIM - 12 else '')
    if z < zf + 0.5:
        return 'box floor' + (' edge' if (x > geo.A_ / 2 - 3 or y > geo.B_ / 2 - 3) else '')
    if x > geo.A_ / 2 - 0.5:
        return 'end wall' + (' by the slot' if abs(p[1]) > 2 else '')
    return 'long wall'


if __name__ == '__main__':
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 0.75)
