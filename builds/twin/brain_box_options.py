"""Three ways to pack the brain box, each with its centre of gravity (2026-11-14). Zach: "whats the shape that all of these things will
be fitting in look like? could you create a view for me that shows the full brain box, with the components inside, maybe a couple packing
options and a little sphere for the position of the center of gravity".

    python builds/twin/brain_box_options.py     # checks with a control, builds/twin/out/brain_box_options_view.html (the "Brain Box Options" artifact)

The parts are his (caliper, his models) or listing sizes; each holder is drawn as the outside of its box (part + 0.25 fit + 2.0 wall a
side), not the box itself. Nothing here is designed or decided: it's three layouts to compare.
- 1 is brain_box.py's layout (2026-11-08): packs along the walls, the PCA and ESP32 stacked on the ESCs.
- 2 is grid_layouts' D, redrawn round today's boxes: packs side by side down the middle, one level.
- 3 is grid_layouts' C, redrawn the same way: packs lying flat on the floor, a deck over them.

Frame: x 0 at the back to 250 at the nose, y across (0 on the centre line), z up from the floor's underside. * = picked or guessed.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import numpy as np
import cadquery as cq
import config
import part_boxes as X
import pi_box as PB
import peg_test as PT

TEMPLATE = os.path.join(HERE, 'brain_box_options_view_template.html')
OUT = os.path.join(config.TWIN_OUT, 'brain_box_options_view.html')
LEN, WID, SHELL = 250.0, 139.5, 2.6          # the 250 cap, print 1's width, its wall and floor
IN_X, IN_Y = (SHELL, LEN - SHELL), WID / 2 - SHELL
FLOOR = SHELL
SIDE = X.FIT + X.T_W                         # a holder's outside past its part, a side: 2.25
UNIT = X.UNIT
BELLY = 24.9                                 # T3's belly over the ground (brain_box.ROBOT_COM's note)
WHEEL = (65.0, 27.0)                         # the wheels coming with the 330s
AXLES = (49.0, 201.0)                        # * T3's 152 wheelbase, centred. The first robot's axles aren't drawn yet
DECK_T = 2.0                                 # * option 3's deck
PLA = 1.24                                   # g/cm3
FILL = dict(wall=0.75, plate=0.9)            # * how solid the body's 2.6 walls and plates print (2 walls + 15 % infill, solid skins)

# parts: size (x, y, z as it sits), grams, what the numbers are from. Grams from grid_layouts.MASS unless marked
PARTS = dict(
    pack=((141.0, 26.0, 45.7), 300, 'Zeee 2S 5200, on edge. Your calipered model.'),
    pack_flat=((141.0, 45.7, 26.0), 300, 'Zeee 2S 5200, lying flat. Your calipered model.'),
    esc=((45.0, 24.0, 34.0), 55, 'Your caliper, 45 x 34 x 24, stood on edge.'),
    esc_flat=((45.0, 34.0, 24.0), 55, 'Your caliper, 45 x 34 x 24, lying flat.'),
    pi=(None, 145, 'Your Pi 5 stack in your rpi5 box (the bored base, the lid over the header), with all 40 Dupont plugs. 145 g with the box.'),
    pca=(None, 21, 'Your PCA9685 in your case. 12 g board + 9 g case.'),
    esp=(None, 10, 'ESP32 dev board: a typical one, 55 x 28. Yours isn\'t modelled yet.'),
    reg=((22.5, 17.5, 5.0), 3, 'Mini560 Pro 5 V regulator: listing size.*'),
    ina=((25.6, 20.4, 4.7), 3, 'INA219 battery meter: listing size.'),
    imu=((20.0, 25.0, 4.6), 3, 'BNO085 IMU: listing size.'),
    alarm=((40.0, 25.0, 12.0), 8, 'LiPo alarm: the review\'s size.*'),
    bec=((48.0, 30.0, 15.0), 0, 'The slot kept for the tail\'s servo BEC. Nothing bought, so it weighs nothing here.'),
    camera=((6.0, 25.0, 24.0), 3, 'IMX219 120-degree camera, in the nose. Listing size.'),
    stop=((16.0, 28.0, 16.0), 15, 'Latching stop button, through the +y wall. Not bought; a guess.*'),
    switch=((7.0, 14.0, 7.0), 2, 'The regulator\'s off switch, through the -y wall. A guess.*'))
# holders: outside size and grams (the slicer's, box + top, draft); the flat ones aren't drawn, so they borrow the on-edge grams
HOLD = dict(pack=(56.0, 41.7), pack_flat=(34.0, 41.7), esc=(42.0, 17.2), esc_flat=(32.0, 17.2), pi=(42.0, 55.7), pca=(35.0, 19.9), esp=(35.0, 15.4),
            reg=(14.0, 7.4), ina=(14.0, 5.1), imu=(14.0, 5.2), alarm=(21.0, 9.7), bec=(21.0, 12.6))
PI_TALL = 72.5                               # the Pi box's underside to its plugs' wire bend (grid_layouts.STACK)
NAMES = dict(pack='pack', pack_flat='pack', esc='ESC', esc_flat='ESC', pi='Pi 5 in its box', pca='PCA9685', esp='ESP32', reg='5 V regulator', ina='INA219',
             imu='IMU', alarm='LiPo alarm', bec='Servo BEC slot', camera='Nose camera', stop='Stop button', switch='Regulator switch')


def size_of(k, rot):
    a, b, c = PARTS[k][0] if PARTS[k][0] else dict(pi=(98.5, 65.6, 57.5), pca=(75.0, 30.0, 11.7), esp=(55.0, 28.0, 9.0))[k]
    return (b, a, c) if rot else (a, b, c)


def place(k, x, y, z=None, rot=0, name=None, holder=True):
    """a part at (x, y), its holder's bottom at z (the floor's top by default). rot 1 turns it a quarter round"""
    z = FLOOR if z is None else z
    a, b, c = size_of(k, rot)
    hold = k in HOLD and holder
    z0 = z + (X.BOTTOM if hold else 0.0)
    P = dict(k=k, name=name or NAMES[k], x=x, y=y, rot=rot, part=(x - a / 2, x + a / 2, y - b / 2, y + b / 2, z0, z0 + c), g=PARTS[k][1], note=PARTS[k][2])
    if k == 'esp':
        P['part'] = P['part'][:4] + (z0 + 0.0, z0 + 9.0)
    if hold:
        h, hg = HOLD[k]
        P['hold'] = (x - a / 2 - SIDE, x + a / 2 + SIDE, y - b / 2 - SIDE, y + b / 2 + SIDE, z, z + h)
        P['hold_g'] = hg
    return P


def wall_parts(x=84.0, z=25.0, cam=38.0):
    """the nose camera and the two things through the side walls, at x, z over the floor's top: wherever the wall is clear inside"""
    return [place('camera', IN_X[1] - 3.0, 0.0, FLOOR + cam, holder=False),
            place('stop', x, IN_Y - 8.0, FLOOR + z, holder=False), place('switch', x, -IN_Y + 3.5, FLOOR + z + 4.0, holder=False)]


def option_1():
    """brain_box.py's layout: packs along the walls, the ESCs down the middle with the PCA and ESP32 on them"""
    ez, pz, kz = X.HEIGHT['esc'], X.HEIGHT['pi'], X.HEIGHT['pack']
    P = [place('pi', 38.0, -1.0, rot=1), place('pack', 165.5, 45.0, name='Drive pack'), place('pack', 165.5, -45.0, name='Pi pack'),
         place('esc', 120.5, 0.0, name='ESC 1'), place('esc', 195.5, 0.0, name='ESC 2'), place('imu', 158.0, 0.0),
         place('pca', 120.5, 0.0, FLOOR + ez), place('esp', 195.5, 0.0, FLOOR + ez),
         place('reg', 38.0, -30.0, FLOOR + pz), place('ina', 38.0, 0.0, FLOOR + pz),
         place('alarm', 113.0, -45.0, FLOOR + kz), place('bec', 113.0, 45.0, FLOOR + kz)]
    return dict(key='stacked', name='1. Stacked, packs on the walls', short='The 11-08 draft', ceiling=X.CEILING, decks=[], parts=P + wall_parts(),
                pros='Every lead was routed and checked at your lengths (brain_box.py). Packs come out the top.',
                cons='The packs sit out at the walls, so the box is slow to roll and twitchy to tip sideways. The PCA and ESP32 stack on the ESCs.')


def option_2():
    """grid_layouts' D, redrawn round today's boxes: the packs side by side down the middle, one level"""
    py, kx = 15.35, 146.0
    P = [place('pi', 37.7, 0.0, rot=1), place('pack', kx, py, name='Drive pack'), place('pack', kx, -py, name='Pi pack'),
         place('esc', 98.0, 45.0, name='ESC 1'), place('esc', 98.0, -45.0, name='ESC 2'),
         place('pca', 163.0, 48.2), place('esp', 153.0, -48.2), place('bec', 209.5, -48.2), place('reg', 217.0, 48.2),
         place('imu', 233.0, -15.0), place('ina', 233.0, 15.1, rot=1), place('alarm', kx, -py, FLOOR + X.HEIGHT['pack'], rot=1)]
    return dict(key='spine', name='2. Packs down the middle', short='One level, heavy parts centred', ceiling=X.CEILING, decks=[], parts=P + wall_parts(98.0, 55.0),
                pros='The heaviest 600 g sits on the centre line: the most centred of the three. One level, so every board lifts straight out.',
                cons='The packs\' leads have the least spare: grid_layouts read 173 and 202 of 210 mm for this layout. The alarm rides on the Pi pack.')


def option_3():
    """grid_layouts' C, redrawn the same way: the packs flat on the floor, the ESCs flat behind them, everything else on a deck"""
    s = FLOOR + HOLD['pack_flat'][0] + 0.5                              # the deck's underside, just over the pack holders
    d = s + DECK_T
    P = [place('pack_flat', 142.55, 25.15, name='Drive pack'), place('pack_flat', 142.55, -25.15, name='Pi pack'),
         place('esc_flat', 27.4, 24.0, name='ESC 1'), place('esc_flat', 27.4, -24.0, name='ESC 2'),
         place('pi', 104.0, 0.0, d), place('pca', 196.75, 48.6, d), place('esp', 185.75, 14.5, d), place('bec', 183.25, -20.0, d),
         place('alarm', 179.25, -52.1, d), place('reg', 228.0, -52.0, d), place('ina', 229.5, -25.5, d), place('imu', 228.0, 14.0, d)]
    return dict(key='flat', name='3. Packs flat, deck over them', short='Packs lowest, box tallest', ceiling=d + PI_TALL - FLOOR, decks=[(52.4, IN_X[1], -IN_Y, IN_Y, s, d)], parts=P + wall_parts(84.0, 45.0, 55.0),
                pros='The packs are as low as they go, so the most weight sits nearest the ground.',
                cons='The box is about 30 mm taller, and the deck and everything on it come out before a pack. The pack and ESC holders aren\'t drawn lying flat yet.')


OPTIONS = (option_1, option_2, option_3)


# ---------------------------------------------------------------- the checks
def overlap(a, b, tol=0.01):
    return all(a[2 * i] < b[2 * i + 1] - tol and b[2 * i] < a[2 * i + 1] - tol for i in range(3))


def outer(p):
    return p.get('hold') or p['part']


def problems(O):
    bad = []
    top = FLOOR + O['ceiling']
    for p in O['parts']:
        o = outer(p)
        if p['k'] in ('stop', 'switch', 'camera'):
            continue
        if o[0] < IN_X[0] - 0.01 or o[1] > IN_X[1] + 0.01 or o[2] < -IN_Y - 0.01 or o[3] > IN_Y + 0.01:
            bad.append('%s past the walls' % p['name'])
        if max(o[5], p['part'][5]) > top + 0.01 and p['k'] != 'pi':
            bad.append('%s through the lid' % p['name'])
    if any(p['k'] == 'pi' and p['part'][4] - X.BOTTOM + PI_TALL > top + 0.01 for p in O['parts']):
        bad.append('the Pi\'s plugs through the lid')
    things = [(p['name'], outer(p)) for p in O['parts']] + [('deck', d) for d in O['decks']]
    for i, (n, a) in enumerate(things):
        for m, b in things[i + 1:]:
            if overlap(a, b):
                bad.append('%s into %s' % (n, m))
    return bad


def body(O):
    """the box: walls, floor, lid (and a deck), as plates of PLA, for the balance"""
    H = O['ceiling']
    walls = (2 * LEN + 2 * (WID - 2 * SHELL)) * SHELL * H
    plate = LEN * WID * SHELL
    out = [('Walls', walls * PLA * FILL['wall'] / 1000, (LEN / 2, 0.0, FLOOR + H / 2)), ('Floor', plate * PLA * FILL['plate'] / 1000, (LEN / 2, 0.0, SHELL / 2)),
           ('Lid', plate * PLA * FILL['plate'] / 1000, (LEN / 2, 0.0, FLOOR + H + SHELL / 2))]
    for d in O['decks']:
        v = (d[1] - d[0]) * (d[3] - d[2]) * (d[5] - d[4])
        out.append(('Deck', v * PLA * FILL['plate'] / 1000, ((d[0] + d[1]) / 2, 0.0, (d[4] + d[5]) / 2)))
    return out


def centre(items):
    A = np.array([(g, *c) for g, c in items if g > 0], float)
    g = A[:, 0].sum()
    return g, (A[:, 0, None] * A[:, 1:]).sum(0) / g


def balance(O):
    parts, holders = [], []
    for p in O['parts']:
        a = p['part']
        z = (a[4] + 18.0) if p['k'] == 'pi' else (a[4] + a[5]) / 2       # the Pi stack's weight sits low in its box (grid_layouts)
        parts.append((p['g'], ((a[0] + a[1]) / 2, (a[2] + a[3]) / 2, z)))
        if 'hold' in p:
            h = p['hold']
            holders.append((p['hold_g'], ((h[0] + h[1]) / 2, (h[2] + h[3]) / 2, (h[4] + h[5]) / 2)))
    B = body(O)
    gp, cp = centre(parts)
    ga, ca = centre(parts + holders + [(g, c) for _, g, c in B])
    roll = sum(g * c[1] ** 2 for g, c in parts) / 1000.0                    # kg mm2 about the centre line, parts only: how slow it is to roll
    return dict(parts_g=gp, parts_c=cp.tolist(), all_g=ga, all_c=ca.tolist(), holders_g=sum(g for g, _ in holders), body=[(n, g) for n, g, _ in B], roll=roll,
                height=FLOOR + O['ceiling'] + SHELL)


ROOM = 3.0    # the clip's room over a box (spring_stack.ROOM): a gap over this and nothing presses the box down


def loose(O):
    """boxes the lid can't press (Zach 2026-11-14: the lids are held by pressure, and many in the view had nothing over them).
    A box is pressed if what sits on it is within ROOM, and that is pressed, up to the lid"""
    lid = FLOOR + O['ceiling']
    items = [(p['name'], outer(p)) for p in O['parts'] if p['k'] not in ('stop', 'switch', 'camera')] + [('deck', d) for d in O['decks']]
    flat = lambda a, b: a[0] < b[1] - .01 and b[0] < a[1] - .01 and a[2] < b[3] - .01 and b[2] < a[3] - .01
    over = {n: [(m, b) for m, b in items if m != n and b[4] >= a[5] - .01 and flat(a, b)] for n, a in items}
    def pressed(n, a, seen=()):
        if lid - a[5] <= ROOM + .01:
            return True
        up = [(m, b) for m, b in over[n] if b[4] - a[5] <= ROOM + .01 and m not in seen]
        return any(pressed(m, b, seen + (n,)) for m, b in up)
    return ['%s (%.0f mm under %s)' % (n, (min([b[4] for m, b in over[n]] or [lid]) - a[5]), 'the next box' if over[n] else 'the lid')
            for n, a in items if n != 'deck' and not pressed(n, a)]


def check():
    ok = True
    res = []
    for f in OPTIONS:
        O = f(); bad = problems(O); b = balance(O)
        ok &= not bad
        c = b['all_c']
        print('%-34s %s | box %3.0f x %5.1f x %5.1f | %4.0f g in all (%4.0f of parts) | CoG %+5.1f along, %+4.1f across, %4.1f up (%4.1f off the ground) | roll %.0f' % (
            O['name'], 'fits' if not bad else 'BAD %s' % bad, LEN, WID, b['height'], b['all_g'], b['parts_g'], c[0] - LEN / 2, c[1], c[2], c[2] + BELLY, b['roll']))
        L = loose(O)
        print('    nothing presses: %s' % (', '.join(L) or 'none'))
        if L:
            O = dict(O, cons=O['cons'] + ' Nothing presses %d of its boxes down: %s.' % (len(L), ', '.join(L)))
        res.append(dict(O, bal=b, loose=L))
    # the control: ESC 1 in option 2 pushed 3 mm toward its pack must read as a collision; and a part off the floor's edge must read as past the walls
    C = option_2(); e = C['parts'][3]; e['hold'] = (e['hold'][0], e['hold'][1], e['hold'][2] - 3.0, e['hold'][3] - 3.0) + e['hold'][4:]
    D = option_1(); q = D['parts'][0]; q['hold'] = (q['hold'][0] - 1.0,) + q['hold'][1:]
    ctl = (problems(C), problems(D))
    print('controls: option 2 with ESC 1 3 mm in: %s | option 1 with the Pi 1 mm back: %s' % tuple(c or 'NOTHING: THE CHECK IS BROKEN' for c in ctl))
    ok &= all(ctl)
    E = option_1(); pc = [p for p in E['parts'] if p['k'] == 'pca'][0]; pc['hold'] = pc['hold'][:5] + (pc['hold'][5] - 5.0,)
    lc = [x for x in loose(E) if x.startswith('PCA')]
    print('control: option 1 with the PCA box 5 mm shorter reads loose: %s' % (lc or 'NOTHING: THE CHECK IS BROKEN'))
    ok &= bool(lc)
    return ok, res


# ---------------------------------------------------------------- the page
def enc(V, F):
    import base64
    return dict(v=base64.b64encode(np.asarray(V, '<f4').tobytes()).decode(), f=base64.b64encode(np.asarray(F, '<u4').tobytes()).decode())


def centred(V, F):
    V = np.asarray(V, float)
    lo, hi = V.min(0), V.max(0)
    V = V - np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
    return enc(V, F)


def meshes():
    """the parts that have a real shape, centred, bottom at 0: the Pi box, the PCA case, the ESP32"""
    base = PB.stl(os.path.join(X.PRINT, 'pi_box_base_bored.stl'))
    lid = PB.lid_in_base(PB.stl(os.path.join(X.PRINT, 'pi_box_lid_over_header.stl')))
    Vb, Fb = PB.mesh(base, 12000); Vl, Fl = PB.mesh(lid, 5000)
    Vp, Fp = PB.box(PB.HDR_X[0], PB.HDR_X[1], PB.HDR_Y[0], PB.HDR_Y[1], PB.PLUG_TOP - PB.HOUSING, PB.PLUG_TOP)
    pi = dict(box=_join([(Vb, Fb), (Vl, Fl)]), plugs=(Vp, Fp))
    B, L = X.case_tris()
    Vc, Fc = PB.mesh(B, 6000); Vd, Fd = PB.mesh(L, 3000)
    E = X.esp_model()
    Ve, Fe = PT.mesh_of(E['board'].union(E['under']).union(E['pins']).union(E['plugs']), 0.1)
    # centre each on its own outline, so a placement's (x, y, floor) puts it in place
    out = {}
    lo = np.vstack([Vb, Vl]).min(0); hi = np.vstack([Vb, Vl]).max(0)
    off = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
    out['pi'] = [enc(pi['box'][0] - off, pi['box'][1]), enc(Vp - off, Fp)]
    lo = np.vstack([Vc, Vd]).min(0); hi = np.vstack([Vc, Vd]).max(0)
    off = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
    out['pca'] = [enc(Vc - off, Fc), enc(Vd - off, Fd)]
    out['esp'] = [centred(Ve, Fe)]
    return out


def _join(parts):
    V, F, n = [], [], 0
    for v, f in parts:
        V.append(v); F.append(np.asarray(f) + n); n += len(v)
    return np.vstack(V), np.vstack(F)


GUESSES = [('The box', '250 x 139.5, 2.6 walls', 'The 250 cap and print 1\'s width, as a plain box. The mule\'s shape (the plain box or T3) isn\'t chosen.'),
           ('Holders', 'outline only', 'Each is drawn as the outside of its box: part + 0.25 + 2.0 a side, at the heights part_boxes.py uses. The pack and ESC boxes for lying flat (option 3) don\'t exist yet.'),
           ('Small parts', 'listing sizes', 'Regulator, INA219, IMU, alarm, camera, stop button and switch.'),
           ('Masses', 'grid_layouts\' list', 'Packs 300, ESC 55, Pi + box 145. The small parts are guesses. Holders from the slicer. Wires, screws and clips aren\'t counted.'),
           ('Body grams', '%.0f %% solid walls, %.0f %% plates' % (FILL['wall'] * 100, FILL['plate'] * 100), 'A guess at how solid 2.6 mm prints on your settings. It moves the CoG a few mm, not the ranking.'),
           ('Wheels', 'T3\'s spacing', 'Axles at x %.0f and %.0f, belly %.1f off the ground, for scale. The motors aren\'t drawn: where they mount isn\'t designed.' % (AXLES[0], AXLES[1], BELLY))]


def page(res):
    M = meshes()
    opts = []
    for O in res:
        opts.append(dict(key=O['key'], name=O['name'], short=O['short'], pros=O['pros'], cons=O['cons'], ceiling=O['ceiling'], decks=O['decks'], bal=O['bal'],
                         parts=[dict(k=p['k'], name=p['name'], part=p['part'], hold=p.get('hold'), g=p['g'], hold_g=p.get('hold_g', 0), note=p['note'], rot=p['rot']) for p in O['parts']]))
    meta = dict(len=LEN, wid=WID, shell=SHELL, floor=FLOOR, belly=BELLY, wheel=WHEEL, axles=AXLES, options=opts, guesses=GUESSES)
    html = open(TEMPLATE, encoding='utf-8').read().replace('/*DATA*/', 'window.MESH=' + json.dumps(M) + ';window.META=' + json.dumps(meta) + ';')
    open(OUT, 'w', encoding='utf-8').write(html)
    print('wrote %s (%.1f MB)' % (OUT, len(html) / 1e6))


if __name__ == '__main__':
    good, res = check()
    if os.path.exists(TEMPLATE):
        page(res)
    print('checks:', 'all pass' if good else 'SOMETHING FAILED')
    sys.exit(0 if good else 1)
