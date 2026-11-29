"""Boxes printed floor down, with no pegs (2026-11-22).

Zach, 2026-11-22, after the PCA box: "will be needing a new bottom part for the pca box as it basically fused to the other part". The
PCA, ESP32 and pack boxes printed mouth down, so their floors bridged over trees grown from the plate up inside them, and the PCA box's
trees fused to it. The IMU cradle and the Pi box print floor down with no pegs (a peg under a floor-down box would hang), and the cradle
passed its bench ("no way its going any where") held by its screws alone. So these boxes lose their pegs and print floor down: nothing
inside them hangs (the head pockets open upward, the windows and diamonds have 45 degree tops or run out through the rim), and no
support goes inside. What changes: the box no longer locates on two pegs before its screws go in; the screws do it (the IMU cradle's way).

    python builds/twin/floor_down.py           # writes out/print/<box>_floordown.stl for each, with the mesh and overhang reports

Each box is its generator's own, with everything under the floor's top face (z < FLOOR, the pegs) cut away.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
from export import write_stl, health
from peg_test import rect, vol, FLOOR
import part_boxes as BX
import overhangs as OH


def no_pegs(w):
    return w.cut(rect(-400, 400, -400, 400, -50, FLOOR))


def boxes():
    import pca_through as PC_, esp_through as ES, pack_vent_box as PVB
    return dict(pca_box=PC_.box(), esp_box=ES.box(), pack_box_vent=PVB.build()['box'])


def main():
    ok = True
    for k, w in boxes().items():
        before = vol(w, rect(-400, 400, -400, 400, -50, FLOOR))
        b = no_pegs(w)
        after = vol(b, rect(-400, 400, -400, 400, -50, FLOOR))
        bb = b.val().BoundingBox()
        p = os.path.join(BX.PRINT, k + '_floordown.stl')
        write_stl(b.translate((0, 0, -bb.zmin)).val().wrapped, p, lin=0.02, ang=0.2)
        h_ok, msg = health(p)
        bad = OH.report(p, quiet=True)
        print('%-15s pegs %.0f mm3 -> %.0f; %s %s\n  overhangs: %s' % (k, before, after, 'ok ' if h_ok else 'BAD', msg,
              '; '.join('z %.1f at (%.0f, %.0f) %.1f mm2' % (o['z'], o['xy'][0], o['xy'][1], o['hang']) for o in bad) or 'none'))
        ok &= bool(h_ok) and before > 1 and after < 1e-3
    print('checks:', 'all pass' if ok else 'SOMETHING FAILED')
    return ok


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
