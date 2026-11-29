"""bd_warehouse trial (2026-11-21; trial venv: python bdw_try.py OUTDIR): ISO M3/M2 screws and a nut as solids, sizes printed, STEPs written."""
import sys, os, time, inspect
from build123d import *
import bd_warehouse.fastener as F
OUT = sys.argv[1]
print([n for n in dir(F) if n[0].isupper()][:60])
print('button types', F.ButtonHeadScrew.types())
print('nut types', F.HexNut.types())
def size(o):
    bb = o.bounding_box(); return round(bb.size.X, 3), round(bb.size.Y, 3), round(bb.size.Z, 3)
items = {}
t = time.time()
items['m3x8_button'] = F.ButtonHeadScrew('M3-0.5', length=8, fastener_type='iso7380_1', simple=True)
items['m3_nut'] = F.HexNut('M3-0.5', fastener_type='iso4032', simple=True)
items['m3x14_socket'] = F.SocketHeadCapScrew('M3-0.5', length=14, fastener_type='iso4762', simple=True)
items['m2x6_socket'] = F.SocketHeadCapScrew('M2-0.4', length=6, fastener_type='iso4762', simple=True)
items['m3x8_button_threaded'] = F.ButtonHeadScrew('M3-0.5', length=8, fastener_type='iso7380_1', simple=False)
print('build %.1f s' % (time.time() - t))
for k, o in items.items():
    print('%-22s bbox %s  vol %.2f  valid %s' % (k, size(o), o.volume, o.is_valid))
    export_step(o, os.path.join(OUT, k + '.step'))
s = items['m3x8_button']
print('button head', {k: s.screw_data[k] for k in s.screw_data} if hasattr(s, 'screw_data') else '')
n = items['m3_nut']; print('nut data', getattr(n, 'nut_data', ''))
print('clearance hole dia M3 by fit:', {f: F.Screw.nominal_clearance_hole_diameter if False else None for f in []})
try:
    for fit in ('Close', 'Normal', 'Loose'):
        print(fit, F.Screw.clearance_hole_diameters if False else items['m3x8_button'].clearance_hole_diameters[fit])
except Exception as e:
    print('clearance err', e)
try:
    print('tap', items['m3x8_button'].tap_hole_diameters)
except Exception as e:
    print('tap err', e)
