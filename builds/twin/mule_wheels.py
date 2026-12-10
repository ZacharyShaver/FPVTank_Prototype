"""Bigger wheels or lower axles under the mule cover (2026-12-06, a comparison to decide by, not a part).

Zach: "assess what different wheel sizes would look like and give better coverage for the bottom ... leave it as is and print bigger
wheels after some of our tests, or we keep it the same and lower the wheels down." The cover's belly costs ground clearance: the floor
stood 11.15 off the ground, the belly's underside stands 5.15.

Two levers, both lifting the body off the ground with the cover unchanged:
  bigger wheels: the axle stays where the brackets put it; the body rises by the radius gained. Nothing else changes, as long as the new
      wheel's inner face stays at 82.25 or further out (the cover's band check covers a wheel to 131 across, and its slab sides stop at 78).
  lower axles, the same wheels: the motors drop against the floor. The steel brackets hold the gearbox centre 27 over their base (the
      shaft 7 under it, the lower of the two holes already), so lowering means printed brackets, and the gearbox's underside is only 8.5
      over the floor's top: past about 7 the gearbox meets the floor and the floor needs slots (a new floor).

The numbers come from today's bench (2026-12-06 test day): 2,100 g, stall 0.63 N m per motor at 2S, 218 rpm free at full. Grip and the
step climb are still the sim's or a guess and say so.   python builds/twin/mule_wheels.py [view]
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import config
import mule_fit as MU
import mule_body as MB
import mule_beetle as BE
import mule_cover as C

OUT = os.path.join(config.TWIN_OUT, 'print-mule-wheels')
MEASURED = dict(mass_g=2100.0, stall_nm=0.63, free_rpm=218.0, wheel_d=67.5, axles=209.5)   # test day, 2026-12-06 (readings file)
GUESS = dict(mu=(0.6, 0.9), step_per_r=21.0 / MU.R_W, hold_frac=1.0 / 3.0)   # grip not measured yet; the sim's 21 mm step; the sim's
                                                                             # "a slope at a third of stall" wheel-size rule
DROP_MAX = 7.0                       # the lower lever's limit on the floor as printed: the gearbox's 8.5 over the floor's top, less a
                                     # printed bracket's 1.5 base under it


def numbers():
    o, corners = MU.drive('B')
    gb_bottom = o['centre'] - MU.GB_D / 2                          # body frame: the gearbox's underside, 11.1 over the floor's bottom
    w = C.weight()
    return dict(R0=MU.R_W, TW=MU.TW_W, axle=o['axle'], gap=o['belly'], belly_z=-C.NUT_DROP - C.T_BELLY, gb_bottom=gb_bottom,
                floor_top=MU.FLOOR if hasattr(MU, 'FLOOR') else 2.6, wheels=[(c['x'], c['s'], c['y_wheel']) for c in corners],
                y_in=C.Y_WHEEL_IN, lips=list(C.LIPS), top=C.Z_TOP + C.PLATE_T, x_back=C.X_BACK - C.PLATE_T, x_front=C.X_FRONT + C.PLATE_T,
                cover_g=w['solid_g'], com_z=w['with_com'][2], drop_max=DROP_MAX, measured=MEASURED, guess=dict(GUESS, mu=list(GUESS['mu'])))


def view():
    import base64
    M = MB.mule()
    body, drive = {}, {}
    V, F = BE.amesh(C.shell(), 0.08, 0.12)
    body['shell'] = (base64.b64encode(V.astype('<f4').tobytes()).decode(), base64.b64encode(F.astype('<u4').tobytes()).decode())
    hw = C.belly_hardware()
    for k, p in dict(head=C.head(), pronotum=C.pronotum(), seam=C.seam(), tag=C.tag_plate(), tag_white=C.tag_white(), tail=C.tail(),
                     screws=C.screw_heads(), camera=C.camera_here(), belly=C.belly(), belly_hw=hw['belly screws'], side_hw=hw['side screws'],
                     under=C.under_floor()).items():
        body[k] = MB.mesh(p, 0.05)
    for k in ('floor', 'shelf'):
        body[k] = MB.mesh(M[k], 0.2)
    for k in ('brackets', 'motors', 'shafts', 'couplings'):
        drive[k] = MB.mesh(M[k], 0.2)
    n = numbers()
    tpl = open(os.path.join(HERE, 'mule_wheels_view_template.html'), encoding='utf-8').read()
    pub = os.path.join(OUT, 'view'); os.makedirs(pub, exist_ok=True)
    open(os.path.join(pub, 'index.html'), 'w', encoding='utf-8').write(tpl.replace('/*DATA*/', 'window.META=' + json.dumps(n) + ';'))
    json.dump(dict(body=body, drive=drive, boxes=MB.box_meshes()), open(os.path.join(pub, 'mule_wheels_mesh.json'), 'w'))
    print('wrote', pub)
    print(json.dumps({k: v for k, v in n.items() if k not in ('wheels',)}, indent=1))
    return 0


def table():
    """the comparison in numbers, for the log: (label, wheel d, drop)"""
    n = numbers()
    W = (n['measured']['mass_g'] + n['cover_g']) / 1000 * 9.81
    rows = []
    for label, d, drop in (('now', 67.5, 0), ('lower 7, printed brackets', 67.5, 7), ('80 wheels', 80, 0), ('90', 90, 0), ('100', 100, 0),
                           ('120', 120, 0)):
        R = d / 2; up = R - n['R0'] + drop
        clear = n['gap'] + n['belly_z'] + up
        gb = n['gap'] + n['gb_bottom'] + R - n['R0']
        push = 4 * n['measured']['stall_nm'] / (R / 1000)
        hill = math.degrees(math.asin(min(1.0, push * n['guess']['hold_frac'] / W)))
        speed = n['measured']['free_rpm'] / 60 * math.pi * d / 1000
        rows.append((label, d, drop, round(min(clear, gb), 1), round(push), round(hill), round(speed, 2), round(n['guess']['step_per_r'] * R)))
    for r in rows:
        print('%-28s d %5.1f drop %2d | clearance %5.1f | push %3d N | hill held at 1/3 stall %2d deg | free %.2f m/s | step ~%d' % r)
    print('weight with the cover %.1f N; grip at mu 0.6-0.9: %.0f-%.0f N' % (W, 0.6 * W, 0.9 * W))
    return 0


if __name__ == '__main__':
    sys.exit(view() if sys.argv[1:2] == ['view'] else table())
