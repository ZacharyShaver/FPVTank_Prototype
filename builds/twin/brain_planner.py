"""The brain box planner (2026-11-22): every box as drawn today, with its part in it, on the modular floor, to arrange by hand.

Zach, 2026-11-22: "lets make the master graphic. A little program that we can use to see all of the parts we have with current design
inside the brain box, with different arrangements. After everything is printed we can work on sim and weight arrangement options."

Each unit comes from its own generator, in the frame every box shares (z up from the floor's underside, the floor 0..2.6, the box's peg
and screw spots on the floor's lattice: x on 15s, y on 7.5 + 15s). The page drags a unit across the floor and snaps it so its spots land
on the floor's holes, turns it a quarter at a time, flags overlaps, and saves named layouts to the page's database, where Claude reads them.

    python builds/twin/brain_planner.py        # exports every unit and the page, out/brain_planner_view.html

Masses are rough and only for the balance ball: the printed parts' grams are the slicer's; the parts are his or guesses (marked).
"""
import base64, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import numpy as np
import cadquery as cq
import config
from peg_test import rect, cyl, FLOOR, PITCH, mesh_of
import part_boxes as BX

CAP = (250.0, 139.5)            # the 250 mm body cap's inside, as grid_layouts.py (L_MAX, W_MAX)
MAX_TRIS = 9000                 # per mesh, for the page's weight


def tess(w, tol=0.08):
    V, F = mesh_of(w, tol)
    return np.asarray(V, float), np.asarray(F).reshape(-1, 3)


def tri_mesh(V, F):
    """decimate a big mesh for the page"""
    if len(F) <= MAX_TRIS:
        return V, F
    import pymeshlab as ml
    ms = ml.MeshSet(); ms.add_mesh(ml.Mesh(V, F))
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=MAX_TRIS, preservenormal=True)
    m = ms.current_mesh()
    return m.vertex_matrix(), m.face_matrix()


def part(name, color, role, w=None, VF=None):
    V, F = VF if VF is not None else tess(w)
    V, F = tri_mesh(V, F)
    return dict(name=name, color=color, role=role, v=base64.b64encode(np.asarray(V, '<f4').tobytes()).decode(),
                f=base64.b64encode(np.asarray(F, '<u4').tobytes()).decode(), bb=[float(x) for x in (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), V[:, 2].max())])


BOXC, TOPC, SCREWC = 0xe0b35c, 0x5fb3a1, 0x55585e


def unit(key, name, parts, sites, mass, note, count=1, holes=(), top_z=None):
    """holes: the free 5.1 holes in the unit's top (its frame), where a stacked box's screws and pegs can go. A top with none, or parts
    standing up through it (plugs), carries nothing"""
    bbs = [p['bb'] for p in parts if p['role'] in ('box', 'top')]
    fp = [min(b[0] for b in bbs), max(b[1] for b in bbs), min(b[2] for b in bbs), max(b[3] for b in bbs)]
    tz = top_z if top_z is not None else max(b[4] for b in bbs)
    return dict(key=key, name=name, parts=parts, sites=[list(map(float, s)) for s in sites], foot=fp, h=max(p['bb'][4] for p in parts),
                top_z=float(tz), holes=[list(map(float, h)) for h in holes], mass=mass, note=note, count=count)


def units():
    out = []
    print('pack box (vented, tall)...')
    import pack_vent_box as PVB
    A = PVB.build(); T = PVB.T
    out.append(unit('pack', 'Pack box (vented)', [part('Box', BOXC, 'box', A['box']), part('Pack', 0x4a78b5, 'part', A['pack']),
                    part('TPU clips', 0xd9604a, 'part', A['under']), part('Top', TOPC, 'top', A['top']),
                    part('Screws', SCREWC, 'part', A['fscrews'].union(A['tscrews']))],
                    T.SCREWS + [(x, y) for x, y in T.SITES if (x, y) not in T.SCREWS], dict(print=63, part=191.5),   # 12-10 his scale: drive pack 256 / 252, Pi bank 129; both pack boxes take the mean (which box holds which is open); was 250, listings
                    'Box and top 63 g (slicer); 191.5 g in each: the mean of his drive pack (254, his scale 12-10) and the Pi bank (129); the listings 250 superseded', count=2,
                    holes=PVB.PT.STACK_AT, top_z=T.TOP_Z0 + BX.LID_T))
    print('ESC box...')
    import esc_through as E
    A = E.build()
    out.append(unit('esc', 'ESC box', [part('Box', BOXC, 'box', A['box']), part('ESC', 0x3d6fb0, 'part', A['esc']), part('TPU clip', 0xd9604a, 'part', A['clip']),
                    part('Top', TOPC, 'top', A['top']), part('Screws', SCREWC, 'part', A['fscrews'].union(A['tscrews']))],
                    E.SITES, dict(print=24, part=48), 'Box and top 24 g (slicer); the ESC 48 g, his scale 12-10, with some of its soldered leads (the guess 55 superseded)', count=2,
                    holes=[(x, y) for x, y in BX.ESC_PEGS if x != 0.0], top_z=E.TOP_Z0 + BX.LID_T))      # the middle two hold the clip
    print('PCA box...')
    import pca_through as PC_
    A = PC_.build(); Bo, Lo = PC_.case_parts()
    case = [part('Your case', 0xd9c39e, 'part', VF=(t.reshape(-1, 3), np.arange(len(t) * 3).reshape(-1, 3))) for t in (Bo, Lo)]
    out.append(unit('pca', 'PCA9685 box', [part('Box', BOXC, 'box', A['box'])] + case + [part('Plugs (guessed)', 0x3a3d43, 'part', A['plugs']),
                    part('Top', TOPC, 'top', A['top']), part('Screws', SCREWC, 'part', A['fscrews'].union(A['tscrews']))],
                    PC_.SITES, dict(print=31, part=11), 'Box and top 31 g (slicer); the board 11 g, his scale 12-10 (the guess of 20 with the case superseded)',
                    holes=BX.grid((-30.0, -15.0, 0.0, 15.0, 30.0)), top_z=PC_.TOP_Z0 + BX.LID_T))
    print('Pi box...')
    import pi_through as PI
    import trimesh
    bx = trimesh.load(PI.BOX_STL)
    hat, plugs, heads = PI.stack()
    pim = trimesh.load(PI.PB.PI_BARE); V = np.asarray(pim.vertices, float)
    V = np.c_[V[:, 0], -V[:, 2], V[:, 1]] + [PI.PB.PI_DX - PI.CX, PI.PB.PI_DY - PI.CY, PI.BOARD_Z + PI.MODEL_DZ]
    out.append(unit('pi', 'Pi 5 box', [part('Box (your tested base)', BOXC, 'box', VF=(np.asarray(bx.vertices), np.asarray(bx.faces))),
                    part('Pi 5', 0x2f8a58, 'part', VF=(V, np.asarray(pim.faces))), part('HAT (your 25)', 0x6a9fd8, 'part', hat),
                    part('Dupont plugs (your 55)', 0x3a3d43, 'part', plugs), part('Top', TOPC, 'top', PI.top())],
                    PI.SCREWS, dict(print=60, part=98), 'Box and top about 60 g (not sliced yet); the Pi 98 g, his scale 12-10 (the stack guess of 145 superseded); its plugs stand up through its top, so nothing stacks on it',
                    holes=(), top_z=PI.RIM_Z + PI.TOP_T))
    print('ESP32 box...')
    import esp_through as ES
    A = ES.build()
    out.append(unit('esp', 'ESP32 box', [part('Box', BOXC, 'box', A['box']), part('ESP32', 0x2a4a9a, 'part', A['board'].union(A['module']).union(A['usb'])),
                    part('Header and plugs', 0x3a3d43, 'part', A['strips'].union(A['plugs'])), part('TPU clip', 0xd9604a, 'part', A['clip']),
                    part('Top', TOPC, 'top', A['top'])], ES.SITES, dict(print=15, part=10), 'Box and top 15 g (slicer); the board 10 g, his scale 12-10 (the guess held); its plugs stand up through its top',
                    holes=(), top_z=ES.TOP_Z0 + BX.LID_T))
    print('IMU cradle...')
    import imu_through as IM
    A, B = IM.build()
    out.append(unit('imu', 'IMU cradle', [part('Cradle', BOXC, 'box', B['cradle']), part('BNO085', 0x7a3fb0, 'part', B['imu']),
                    part('Plugs', 0x3a3d43, 'part', B['housings'])], IM.SCREWS, dict(print=3, part=3), 'Cradle 3 g (slicer), passed its bench; the board 3 g'))
    print('quarter box...')
    import coin_box as CB
    u = unit('coins', 'Quarter box (ballast)', [part('Box', BOXC, 'box', CB.box()), part('Quarters (full)', 0xb8bcc2, 'part', CB.coins()),
             part('Top', TOPC, 'top', CB.top())], CB.SCREWS, dict(print=24, part=0), 'Box and top 24 g (slicer); each US quarter 5.67 g, up to 36',
             holes=(), top_z=CB.TOP_Z0 + BX.LID_T)
    u.update(coin_g=CB.COIN_G, coin_max=2 * CB.PER_STACK)
    out.append(u)
    ina = rect(-12.7, 12.7, -10.2, 10.2, FLOOR + 3.0, FLOOR + 12.0)
    out.append(unit('ina', 'INA219 (not drawn yet)', [part('Placeholder: 25.4 x 20.3, waits on soldering', 0x9aa0a8, 'box', ina)], [(0.0, 7.5), (0.0, -7.5)],
                    dict(print=8, part=3), 'Not drawn: waits on his soldering. A block the listing\'s size'))
    return out


def lattice():
    return 0.0, 7.5


def place_ok(fp, x, y, r, placed, cap=CAP, gap=1.0):
    x0, x1, y0, y1 = rot_fp(fp, r)
    a = (x + x0, x + x1, y + y0, y + y1)
    if a[0] < 0 or a[1] > cap[0] or a[2] < -cap[1] / 2 or a[3] > cap[1] / 2:
        return None
    for b in placed:
        if a[0] < b[1] + gap and b[0] < a[1] + gap and a[2] < b[3] + gap and b[2] < a[3] + gap:
            return None
    return a


def rot_fp(fp, r):
    x0, x1, y0, y1 = fp
    for _ in range(r % 4):
        x0, x1, y0, y1 = -y1, -y0, x0, x1
    return x0, x1, y0, y1


def snap_offset(site, r):
    """the shift that puts a unit's first spot on the lattice after r quarter turns"""
    sx, sy = site
    for _ in range(r % 4):
        sx, sy = -sy, sx
    ox, oy = lattice()
    return (ox - sx) % PITCH, (oy - sy) % PITCH


def rot_pt(p, r):
    x, y = p
    for _ in range(r % 4):
        x, y = -y, x
    return x, y


def stack_on(u, sup, used, placed3d):
    """a place for unit u on top of a placed unit sup (dict with key, x, y, r, top_z, holes): every site of u on a free hole of sup's top,
    nothing else up there in the way. Returns (x, y, r, box3d) or None"""
    holes = [(sup['x'] + a, sup['y'] + b) for a, b in (rot_pt(h, sup['r']) for h in sup['holes'])]
    free = [h for h in holes if all(abs(h[0] - q[0]) > 0.5 or abs(h[1] - q[1]) > 0.5 for q in used)]
    z0 = sup['top_z'] - FLOOR
    for r in (0, 1, 2, 3):
        S = [rot_pt(s, r) for s in u['sites']]
        for hx, hy in free:
            x, y = hx - S[0][0], hy - S[0][1]
            if not all(any(abs(x + a - fx) < 0.5 and abs(y + b - fy) < 0.5 for fx, fy in free) for a, b in S):
                continue
            f = rot_fp(u['foot'], r)
            box = (x + f[0], x + f[1], y + f[2], y + f[3], z0 + FLOOR, z0 + u['h'])
            if any(box[0] < o[1] - 0.01 and o[0] < box[1] - 0.01 and box[2] < o[3] - 0.01 and o[2] < box[3] - 0.01 and box[4] < o[5] - 0.01 and o[4] < box[5] - 0.01
                   for o in placed3d):
                continue
            return x, y, r, box, [(x + a, y + b) for a, b in S]
    return None


def auto_pack(U):
    """bottom-left packing in the 250 cap, biggest first, quarter turns tried, positions on the lattice; what won't fit on the floor
    is stacked on a top whose free holes take all its screw and peg spots"""
    inst = [(u, i) for u in U for i in range(u['count'])]
    inst.sort(key=lambda t: -(t[0]['foot'][1] - t[0]['foot'][0]) * (t[0]['foot'][3] - t[0]['foot'][2]))
    placed, out = [], []
    for u, i in inst:
        best = None
        for r in (0, 1):
            dx, dy = snap_offset(u['sites'][0], r)
            for xi in range(0, int(CAP[0] / PITCH) + 2):
                for yj in range(-int(CAP[1] / PITCH) - 2, int(CAP[1] / PITCH) + 2):
                    x, y = xi * PITCH + dx, yj * PITCH + dy
                    a = place_ok(u['foot'], x, y, r, placed)
                    if a and (best is None or (a[0], -a[3]) < (best[0][0], -best[0][3])):
                        best = (a, x, y, r)
        if best is None:
            out.append(dict(key=u['key'], i=i, x=None, y=None, r=0, u=u))
            continue
        placed.append(best[0]); out.append(dict(key=u['key'], i=i, x=best[1], y=best[2], r=best[3], u=u))
    # the leftovers go up a level
    placed3d = [(a[0], a[1], a[2], a[3], FLOOR, o['u']['h']) for a, o in zip(placed, [o for o in out if o['x'] is not None])]
    used = []
    for o in out:
        if o['x'] is not None:
            continue
        u = o['u']
        for sup in sorted([q for q in out if q['x'] is not None and q['u']['holes']], key=lambda q: -len(q['u']['holes'])):
            got = stack_on(u, dict(x=sup['x'], y=sup['y'], r=sup['r'], top_z=sup['u']['top_z'], holes=sup['u']['holes']), used, placed3d)
            if got:
                o.update(x=got[0], y=got[1], r=got[2], on='%s-%d' % (sup['key'], sup['i']))
                placed3d.append(got[3]); used += got[4]
                break
    for o in out:
        o.pop('u', None)
    return out


def line_up(U):
    out, x = [], 0.0
    for u in U:
        for i in range(u['count']):
            dx, dy = snap_offset(u['sites'][0], 0)
            w = u['foot'][1] - u['foot'][0]
            xx = x - u['foot'][0] + 2.0
            xx = round((xx - dx) / PITCH) * PITCH + dx
            while xx + u['foot'][0] < x + 1.0:
                xx += PITCH
            out.append(dict(key=u['key'], i=i, x=xx, y=dy + round((-dy) / PITCH) * PITCH, r=0))
            x = xx + u['foot'][1]
    return out


def mass_of(u, coins=0):
    return u['mass']['print'] + u['mass']['part'] + (coins * u.get('coin_g', 0.0))


def com(entries, U):
    """the balance point in x, y, as the page reckons it: each box's mass at its footprint's middle"""
    by = {u['key']: u for u in U}
    m = sx = sy = 0.0
    for e in entries:
        if e.get('x') is None or e.get('on') is False:
            continue
        u = by[e['key']]; f = rot_fp(u['foot'], e['r']); w = mass_of(u, e.get('coins', 0))
        m += w; sx += w * (e['x'] + (f[0] + f[1]) / 2); sy += w * (e['y'] + (f[2] + f[3]) / 2)
    return (sx / m, sy / m, m) if m else (0.0, 0.0, 0.0)


def balance_pack(U, trials=400, seed=1):
    """many layouts on the floor and stacked, each box placed where it pulls the balance toward the cap's middle (with some chance), then
    the quarter box placed and filled to pull the rest of the way. Keeps the layout whose balance lands nearest the middle"""
    import random
    rng = random.Random(seed)
    target = (CAP[0] / 2, 0.0)
    main_units = [u for u in U if u['key'] != 'coins']
    coin = next(u for u in U if u['key'] == 'coins')
    best = None
    for trial in range(trials):
        inst = [(u, i) for u in main_units for i in range(u['count'])]
        inst.sort(key=lambda t: -(t[0]['foot'][1] - t[0]['foot'][0]) * (t[0]['foot'][3] - t[0]['foot'][2]) * (0.6 + 0.8 * rng.random()))
        placed2d, placed3d, entries, used, M, SX, SY, ok = [], [], [], [], 0.0, 0.0, 0.0, True
        for u, i in inst:
            w = mass_of(u)
            cands = []
            for r in (0, 1):
                dx, dy = snap_offset(u['sites'][0], r)
                f = rot_fp(u['foot'], r)
                for xi in range(0, int(CAP[0] / PITCH) + 2):
                    for yj in range(-int(CAP[1] / PITCH) - 2, int(CAP[1] / PITCH) + 2):
                        x, y = xi * PITCH + dx, yj * PITCH + dy
                        a = place_ok(u['foot'], x, y, r, placed2d)
                        if a:
                            cx, cy = x + (f[0] + f[1]) / 2, y + (f[2] + f[3]) / 2
                            d = np.hypot((SX + w * cx) / (M + w) - target[0], (SY + w * cy) / (M + w) - target[1])
                            cands.append((d, x, y, r, a, cx, cy, None))
            if not cands:          # up a level
                for e in entries:
                    su = e['u']
                    if not su['holes'] or e.get('on'):
                        continue
                    got = stack_on(u, dict(x=e['x'], y=e['y'], r=e['r'], top_z=su['top_z'], holes=su['holes']), used, placed3d)
                    if got:
                        f = rot_fp(u['foot'], got[2]); cx, cy = got[0] + (f[0] + f[1]) / 2, got[1] + (f[2] + f[3]) / 2
                        d = np.hypot((SX + w * cx) / (M + w) - target[0], (SY + w * cy) / (M + w) - target[1])
                        cands.append((d, got[0], got[1], got[2], None, cx, cy, (e, got)))
            if not cands:
                ok = False
                break
            cands.sort(key=lambda c: c[0])
            c = cands[min(len(cands) - 1, int(rng.random() ** 3 * min(6, len(cands))))]
            ent = dict(key=u['key'], i=i, x=c[1], y=c[2], r=c[3], u=u)
            if c[4] is not None:
                placed2d.append(c[4]); placed3d.append((c[4][0], c[4][1], c[4][2], c[4][3], FLOOR, u['h']))
            else:
                e, got = c[7]; ent['on'] = '%s-%d' % (e['key'], e['i']); placed3d.append(got[3]); used += got[4]
            entries.append(ent); M += w; SX += w * c[5]; SY += w * c[6]
        if not ok:
            continue
        # the quarter box: every free floor spot, every fill
        cb = None
        for r in (0, 1):
            dx, dy = snap_offset(coin['sites'][0], r)
            f = rot_fp(coin['foot'], r)
            for xi in range(0, int(CAP[0] / PITCH) + 2):
                for yj in range(-int(CAP[1] / PITCH) - 2, int(CAP[1] / PITCH) + 2):
                    x, y = xi * PITCH + dx, yj * PITCH + dy
                    if not place_ok(coin['foot'], x, y, r, placed2d):
                        continue
                    cx, cy = x + (f[0] + f[1]) / 2, y + (f[2] + f[3]) / 2
                    for k in range(0, coin['coin_max'] + 1):
                        w = mass_of(coin, k)
                        d = np.hypot((SX + w * cx) / (M + w) - target[0], (SY + w * cy) / (M + w) - target[1])
                        if cb is None or d < cb[0]:
                            cb = (d, x, y, r, k)
        d0 = np.hypot(SX / M - target[0], SY / M - target[1])
        score = cb[0] if cb else d0
        if best is None or score < best[0]:
            ents = [dict({k: v for k, v in e.items() if k != 'u'}) for e in entries]
            if cb:
                ents.append(dict(key='coins', i=0, x=cb[1], y=cb[2], r=cb[3], coins=cb[4]))
            best = (score, ents, d0, cb)
    return best


def layout_ok(ents, by):
    """every box inside the cap; floor boxes don't overlap; a stacked box's spots all on free holes of the top it sits on, and it hits
    nothing else. ents: dicts with key, i, x, y, r, on (the id of the box it sits on, or None). Returns the boxes' 3D extents or None"""
    ids = {'%s-%d' % (e['key'], e['i']): e for e in ents}
    ext, z0 = {}, {}

    def base(e, seen=()):
        if not e.get('on'):
            return 0.0
        s = ids.get(e['on'])
        if s is None or s is e or id(s) in seen:          # a box on itself, or a loop of boxes on each other
            return None
        b = base(s, seen + (id(e),))
        return None if b is None else b + by[s['key']]['top_z'] - FLOOR
    for e in ents:
        u = by[e['key']]; f = rot_fp(u['foot'], e['r']); b = base(e)
        if b is None:
            return None
        ext[id(e)] = (e['x'] + f[0], e['x'] + f[1], e['y'] + f[2], e['y'] + f[3], b + FLOOR, b + u['h'])
        a = ext[id(e)]
        if a[0] < -0.01 or a[1] > CAP[0] + 0.01 or a[2] < -CAP[1] / 2 - 0.01 or a[3] > CAP[1] / 2 + 0.01:
            return None
    used = {}
    for e in ents:
        if not e.get('on'):
            continue
        s = ids[e['on']]; su = by[s['key']]
        holes = [(s['x'] + a, s['y'] + b) for a, b in (rot_pt(h, s['r']) for h in su['holes'])]
        for a, b in (rot_pt(q, e['r']) for q in by[e['key']]['sites']):
            w = (e['x'] + a, e['y'] + b)
            if not any(abs(w[0] - h[0]) < 0.5 and abs(w[1] - h[1]) < 0.5 for h in holes):
                return None
            k = (round(w[0], 1), round(w[1], 1))
            if k in used:
                return None
            used[k] = e
    L = list(ents)
    for i in range(len(L)):
        for j in range(i + 1, len(L)):
            a, b = ext[id(L[i])], ext[id(L[j])]
            ia, ib = '%s-%d' % (L[i]['key'], L[i]['i']), '%s-%d' % (L[j]['key'], L[j]['i'])
            if L[i].get('on') == ib or L[j].get('on') == ia:
                continue
            if a[0] < b[1] - 0.01 and b[0] < a[1] - 0.01 and a[2] < b[3] - 0.01 and b[2] < a[3] - 0.01 and a[4] < b[5] - 0.01 and b[4] < a[5] - 0.01:
                return None
    return ext


def balance_search(U, start, iters=6000, seed=7):
    """hill-climb from a layout that fits: move one box (and whatever sits on it) to another floor spot, turn it, or set it on a top, and keep
    the move if the layout still fits and the balance comes nearer the cap's middle. Then the quarter box, placed and filled"""
    import random, copy
    rng = random.Random(seed)
    by = {u['key']: u for u in U}
    target = (CAP[0] / 2, 0.0)
    cur = [dict(key=e['key'], i=e['i'], x=e['x'], y=e['y'], r=e['r'], on=e.get('on'), coins=e.get('coins', 0)) for e in start
           if e.get('x') is not None and e.get('on') is not False]
    assert layout_ok(cur, by) is not None, 'the start layout does not fit'
    if 'coins' in by and not any(q['key'] == 'coins' for q in cur):      # the quarter box joins the search from its first free spot
        coin = by['coins']
        for r in (0, 1, 2, 3):
            dx, dy = snap_offset(coin['sites'][0], r); site = rot_pt(coin['sites'][0], r)
            spots = [(xi * PITCH + dx, yj * PITCH + dy, None) for xi in range(0, int(CAP[0] / PITCH) + 2) for yj in range(-10, 10)]
            for q in cur:
                for a, b in (rot_pt(h, q['r']) for h in by[q['key']]['holes']):
                    spots.append((q['x'] + a - site[0], q['y'] + b - site[1], '%s-%d' % (q['key'], q['i'])))
            got = next((sp for sp in spots if layout_ok(cur + [dict(key='coins', i=0, x=sp[0], y=sp[1], r=r, on=sp[2], coins=0)], by) is not None), None)
            if got:
                cur.append(dict(key='coins', i=0, x=got[0], y=got[1], r=r, on=got[2], coins=0))
                break

    def dist(ents):
        x, y, m = com(ents, U)
        return np.hypot(x - target[0], y - target[1])
    best = dist(cur)
    nx, ny = int(CAP[0] / PITCH) + 2, int(CAP[1] / PITCH) + 2
    for it in range(iters):
        new = copy.deepcopy(cur)
        e = rng.choice(new)
        eid = '%s-%d' % (e['key'], e['i'])
        riders = [q for q in new if q.get('on') == eid]
        mv = rng.random()
        if e['key'] == 'coins' and rng.random() < 0.4:   # more or fewer quarters
            e['coins'] = max(0, min(by['coins']['coin_max'], e.get('coins', 0) + rng.choice((-3, -2, -1, 1, 2, 3))))
        elif mv < 0.55:                                    # another floor spot, maybe turned (riders come along when not turned)
            r = e['r'] if riders else rng.choice((0, 1, 2, 3))
            dx, dy = snap_offset(by[e['key']]['sites'][0], r)
            x, y = rng.randrange(0, nx) * PITCH + dx, rng.randrange(-ny, ny) * PITCH + dy
            ox, oy = x - e['x'], y - e['y']
            e.update(x=x, y=y, r=r, on=None)
            for q in riders:
                q['x'] += ox; q['y'] += oy
        elif mv < 0.85 and not riders:                    # onto a top
            sups = [q for q in new if by[q['key']]['holes'] and q is not e and q.get('on') != eid]
            if not sups:
                continue
            s_ = rng.choice(sups)
            holes = [(s_['x'] + a, s_['y'] + b) for a, b in (rot_pt(h, s_['r']) for h in by[s_['key']]['holes'])]
            r = rng.choice((0, 1, 2, 3)); site = rot_pt(by[e['key']]['sites'][0], r); h = rng.choice(holes)
            e.update(x=h[0] - site[0], y=h[1] - site[1], r=r, on='%s-%d' % (s_['key'], s_['i']))
        else:                                             # swap two boxes of the same kind of footprint
            o = rng.choice([q for q in new if q is not e])
            e['x'], o['x'], e['y'], o['y'], e['r'], o['r'], e['on'], o['on'] = o['x'], e['x'], o['y'], e['y'], o['r'], e['r'], o['on'], e['on']
        if layout_ok(new, by) is None:
            continue
        d = dist(new)
        if d < best - 1e-6:
            cur, best = new, d
    # the quarter box: already placed by the search, its fill tuned a coin at a time; else every spot it fits, every fill
    coin = by['coins']; cb = None
    have = next((q for q in cur if q['key'] == 'coins'), None)
    if have is not None:
        for k in range(0, coin['coin_max'] + 1):
            have['coins'] = k
            d = dist(cur)
            if cb is None or d < cb[0]:
                cb = (d, have['x'], have['y'], have['r'], k, have.get('on'))
        have['coins'] = cb[4]
        return [dict(q) for q in cur], best, cb
    spots = []
    for r in (0, 1, 2, 3):
        dx, dy = snap_offset(coin['sites'][0], r)
        spots += [(xi * PITCH + dx, yj * PITCH + dy, r, None) for xi in range(0, nx) for yj in range(-ny, ny)]
        site = rot_pt(coin['sites'][0], r)
        for q in cur:
            if by[q['key']]['holes']:
                for a, b in (rot_pt(h, q['r']) for h in by[q['key']]['holes']):
                    spots.append((q['x'] + a - site[0], q['y'] + b - site[1], r, '%s-%d' % (q['key'], q['i'])))
    for x, y, r, on in spots:
        trial = cur + [dict(key='coins', i=0, x=x, y=y, r=r, on=on, coins=0)]
        if layout_ok(trial, by) is None:
            continue
        for k in range(0, coin['coin_max'] + 1):
            trial[-1]['coins'] = k
            d = dist(trial)
            if cb is None or d < cb[0]:
                cb = (d, x, y, r, k, on)
    out = [dict(q) for q in cur]
    if cb:
        out.append(dict(key='coins', i=0, x=cb[1], y=cb[2], r=cb[3], on=cb[5], coins=cb[4]))
    return out, best, cb


def main():
    U = units()
    base = [u for u in U if u['key'] != 'coins']
    presets = dict(packed=auto_pack(base), line=line_up(base))
    for k in ('packed', 'line'):
        for e in presets[k]:
            if e['key'] == 'coins':
                e['on'] = False
    x0, y0, _ = com(presets['packed'], U)
    print('auto-packed: the balance %.1f mm off the middle' % np.hypot(x0 - CAP[0] / 2, y0))
    runs = [balance_search(U, presets['packed'], seed=sd) for sd in range(1, 41)]
    ents, d_no, cb = min(runs, key=lambda r: r[2][0] if r[2] else r[1])
    presets['balanced'] = ents
    print('balanced: %.1f mm off the middle by moving boxes, %.1f with %d quarters (%.0f g) in the quarter box' % (d_no, cb[0] if cb else d_no, cb[4] if cb else 0, (cb[4] if cb else 0) * 5.67))
    bx, by_, bm = com(ents, U)
    print('  check: the balance at x %.1f, y %.1f, %.0f g (the middle is x %.1f, y 0); stacked: %s' % (bx, by_, bm, CAP[0] / 2, ', '.join('%s-%d on %s' % (e['key'], e['i'], e['on']) for e in ents if e.get('on')) or 'none'))
    miss = [p for p in presets['packed'] if p['x'] is None]
    up = [p for p in presets['packed'] if p.get('on')]
    print('auto-packed in the 250 x 139.5 cap: %d of %d placed, %d of them stacked%s' % (len(presets['packed']) - len(miss), len(presets['packed']), len(up),
          '' if not miss else '; left out: ' + ', '.join('%s %d' % (m['key'], m['i'] + 1) for m in miss)))
    for p in up:
        print('  %s %d on %s' % (p['key'], p['i'] + 1, p['on']))
    for u in U:
        print('  %-24s %5.1f x %5.1f footprint, %4.1f tall' % (u['name'], u['foot'][1] - u['foot'][0], u['foot'][3] - u['foot'][2], u['h']))
    meta = dict(cap=CAP, floor=FLOOR, pitch=PITCH, lattice=lattice(), presets=presets)
    html = open(os.path.join(HERE, 'brain_planner_view_template.html'), encoding='utf-8').read()
    html = html.replace('/*DATA*/', 'window.UNITS=' + json.dumps(U) + ';window.META=' + json.dumps(meta) + ';')
    p = os.path.join(config.TWIN_OUT, 'brain_planner_view.html'); open(p, 'w', encoding='utf-8').write(html)
    print('wrote %s (%.1f MB)' % (p, len(html) / 1e6))


if __name__ == '__main__':
    main()
