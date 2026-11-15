"""Overhangs a part prints in mid-air, read from its print-oriented STL (K51, 2026-11-15).

Why: the screw pad test (2026-11-14) was sliced with supports off. Each hollow-peg station's pad starts as a
ring (3.1 to 6.3 across) over the floor's 6.3 hole, with nothing under its inner edge, and the ring's first
layers drooped into the hole as strands (L28). Supports off had been copied from script to script since the
part boxes, whose only ceilings are bridges across walls (C23).

The rule: a downward face above the bed (within 30 degrees of flat, Orca's support threshold) needs something
under it. Each such patch is followed round its edge: just outside and below each edge, is there plastic (an anchor)?
Then, as the slicer bridges, straight lines in one direction: a point is bridged when its line meets an anchor
both ways. The best of 12 directions leaves some area that no line reaches:
  bridge    under 4 mm2 left: the slicer spans it (the box ceiling, the lead slots' tops, blind pilot ends)
  overhang  more: a ring round a hole, a ledge, a ceiling with a hole in it. Supports, or redraw it

    python tools/overhangs.py part.stl [...]      list each part's patches; exit 1 if any overhang

orca.py runs this on every STL it is asked to slice with supports off, and refuses an overhang.
"""
import sys
import numpy as np

COS = np.cos(np.radians(30.0))   # Orca's support_threshold_angle in his settings
PROBE = 0.3                      # mm out from the edge and down from it
HANG_MIN = 4.0                   # mm2 no bridge or 0.5 mm ledge reaches. Set on two prints: the 140 box's lead-slot tops
                                 # read 3.5 and printed clean; the screw pad rings read 7.5 and drooped. Past those, a guess
STEP = 0.4                       # mm between sample points
CANT = 0.5                       # mm a ledge may reach past an anchored edge with nothing under it


def load(stl):
    raw = open(stl, 'rb').read()
    n = int.from_bytes(raw[80:84], 'little')
    if len(raw) == 84 + 50 * n:
        t = np.frombuffer(raw, dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]), count=n, offset=84)
        return t['v'].astype(float)
    pts = [list(map(float, l.split()[1:4])) for l in raw.decode('latin-1').splitlines() if l.strip().startswith('vertex')]
    return np.array(pts, float).reshape(-1, 3, 3)


def inside(T, P):
    """points P inside the closed mesh T: crossings of a ray straight up (parity)"""
    a, b, c = T[:, 0], T[:, 1], T[:, 2]
    lo, hi = T[:, :, :2].min(1), T[:, :, :2].max(1)
    out = np.zeros(len(P), bool)
    for i, p in enumerate(P + np.array([1.3e-4, 0.7e-4, 0.0])):
        k = np.where((lo[:, 0] <= p[0]) & (hi[:, 0] >= p[0]) & (lo[:, 1] <= p[1]) & (hi[:, 1] >= p[1]))[0]
        if not len(k):
            continue
        A, B, C = a[k], b[k], c[k]
        d = (B[:, 0] - A[:, 0]) * (C[:, 1] - A[:, 1]) - (C[:, 0] - A[:, 0]) * (B[:, 1] - A[:, 1])
        ok = np.abs(d) > 1e-12
        A, B, C, d = A[ok], B[ok], C[ok], d[ok]
        u = ((B[:, 0] - p[0]) * (C[:, 1] - p[1]) - (C[:, 0] - p[0]) * (B[:, 1] - p[1])) / d
        v = ((C[:, 0] - p[0]) * (A[:, 1] - p[1]) - (A[:, 0] - p[0]) * (C[:, 1] - p[1])) / d
        w = 1 - u - v
        hit = (u >= 0) & (v >= 0) & (w >= 0)
        z = u * A[:, 2] + v * B[:, 2] + w * C[:, 2]
        out[i] = np.count_nonzero(hit & (z > p[2])) % 2 == 1
    return out


def unbridged(tri, S, held):
    """the slicer lays a bridge as straight lines in one direction, each anchored at both ends. Try directions
    every 15 degrees; for each, a point of the patch is bridged when its line meets an anchored edge both ways.
    Points within CANT of an anchored edge count as held.
    Returns the area no direction can bridge (at the best direction) and that direction's longest line."""
    if not len(S):
        return 0.0, 0.0
    A = np.array([s[0] for s in S]); E = np.array([s[1] for s in S]) - A
    t2 = tri[:, :, :2]
    lo, hi = t2.reshape(-1, 2).min(0), t2.reshape(-1, 2).max(0)
    gx, gy = np.meshgrid(np.arange(lo[0] + STEP / 2, hi[0], STEP), np.arange(lo[1] + STEP / 2, hi[1], STEP))
    Q = np.c_[gx.ravel(), gy.ravel()] + np.array([0.9e-4, 1.7e-4])
    keep = np.zeros(len(Q), bool)
    for t in t2:                                   # points inside the patch
        a, b, c = t
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-12:
            continue
        u = ((b[0] - Q[:, 0]) * (c[1] - Q[:, 1]) - (c[0] - Q[:, 0]) * (b[1] - Q[:, 1])) / d
        v = ((c[0] - Q[:, 0]) * (a[1] - Q[:, 1]) - (a[0] - Q[:, 0]) * (c[1] - Q[:, 1])) / d
        keep |= (u >= 0) & (v >= 0) & (1 - u - v >= 0)
    Q = Q[keep]
    if len(Q) and held.any():                      # a short ledge off an anchored edge prints as a cantilever
        Ah, Eh = A[held], E[held]
        W = Q[:, None, :] - Ah[None]
        s_ = np.clip((W * Eh[None]).sum(-1) / np.maximum((Eh * Eh).sum(-1), 1e-12), 0, 1)
        dist = np.linalg.norm(W - s_[..., None] * Eh[None], axis=-1).min(1)
        Q = Q[dist > CANT]
    if not len(Q):
        return 0.0, 0.0
    best = (len(Q) + 1, 0.0)
    for ang in np.radians(np.arange(0, 180, 15)):
        u = np.array([np.cos(ang), np.sin(ang)])
        den = u[0] * E[:, 1] - u[1] * E[:, 0]                       # Q + t u = A + s E
        ok = np.abs(den) > 1e-12
        W = A[None, ok, :] - Q[:, None, :]
        t = (W[..., 0] * E[ok, 1] - W[..., 1] * E[ok, 0]) / den[ok]
        sp = (W[..., 0] * u[1] - W[..., 1] * u[0]) / den[ok]
        hit = (sp >= -1e-9) & (sp <= 1 + 1e-9)
        h = held[ok]
        tf = np.where(hit & (t > 1e-6), t, np.inf); tb = np.where(hit & (t < -1e-6), -t, np.inf)
        jf, jb = tf.argmin(1), tb.argmin(1)
        r = np.arange(len(Q))
        good = np.isfinite(tf[r, jf]) & np.isfinite(tb[r, jb]) & h[jf] & h[jb]
        bad = np.count_nonzero(~good)
        if bad < best[0]:
            best = (bad, float((tf[r, jf] + tb[r, jb])[good].max()) if good.any() else 0.0)
    return best[0] * STEP * STEP, best[1]


def patches(stl):
    T = load(stl)
    nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    ln = np.linalg.norm(nrm, axis=1)
    good = ln > 1e-12
    nz = np.zeros(len(T)); nz[good] = nrm[good, 2] / ln[good]
    z0 = T[:, :, 2].min()
    down = np.where((nz < -COS) & (T[:, :, 2].min(1) > z0 + 0.1))[0]
    if not len(down):
        return []
    key = np.round(T[down].reshape(-1, 3), 3)
    _, vid = np.unique(key, axis=0, return_inverse=True)
    vid = vid.reshape(-1, 3)
    parent = list(range(vid.max() + 1))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for t in vid:
        for j in (1, 2):
            ra, rb = find(t[0]), find(t[j])
            if ra != rb:
                parent[ra] = rb
    group = np.array([find(t[0]) for t in vid])
    out = []
    for g in np.unique(group):
        idx = np.where(group == g)[0]
        edges = {}
        for i in idx:
            for a_, b_ in ((0, 1), (1, 2), (2, 0)):
                e = tuple(sorted((vid[i, a_], vid[i, b_])))
                edges.setdefault(e, []).append((i, a_, b_))
        rim = [v[0] for v in edges.values() if len(v) == 1]
        tri = T[down[idx]]
        area = 0.5 * np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1).sum()
        P, L, S = [], [], []
        for i, a_, b_ in rim:
            t = T[down[i]]
            m = (t[a_] + t[b_]) / 2
            d = t[b_, :2] - t[a_, :2]
            n = np.array([-d[1], d[0]]); nn = np.linalg.norm(n)
            if nn < 1e-9:
                continue
            n /= nn
            if np.dot(n, t.mean(0)[:2] - m[:2]) > 0:
                n = -n
            P.append([m[0] + PROBE * n[0], m[1] + PROBE * n[1], m[2] - PROBE]); L.append(nn)
            S.append((t[a_, :2], t[b_, :2]))
        P, L = np.array(P), np.array(L)
        held = inside(T, P) if len(P) else np.zeros(0, bool)
        free = L[~held].sum()
        hang, span = unbridged(tri, S, held)
        b0, b1 = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
        out.append(dict(kind='overhang' if hang > HANG_MIN else 'bridge', z=float(b0[2]), area=float(area), hang=float(hang),
                        span=float(span), free=float(free), xy=((b0[:2] + b1[:2]) / 2).round(1).tolist(),
                        size=(b1[:2] - b0[:2]).round(1).tolist()))
    return sorted(out, key=lambda p: (p['kind'] != 'overhang', p['z']))


def report(stl, quiet=False):
    P = patches(stl)
    bad = [p for p in P if p['kind'] == 'overhang']
    if not quiet:
        print('%s: %d overhang, %d bridge' % (stl, len(bad), len(P) - len(bad)))
        for p in P:
            print('  %-8s z %5.1f  at %-14s %5.1f x %-5.1f  %6.1f mm2, %5.1f mm2 no bridge reaches, longest bridge %5.1f' % (
                p['kind'], p['z'], tuple(p['xy']), p['size'][0], p['size'][1], p['area'], p['hang'], p['span']))
    return bad


if __name__ == '__main__':
    n = sum(len(report(s)) for s in sys.argv[1:])
    sys.exit(1 if n else 0)
