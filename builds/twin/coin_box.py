"""The quarter box (2026-11-22): ballast in US quarters, to trim the brain box's balance.

Zach, 2026-11-22: "can it be organized to balance ... couldnt you make a quarter box. to offset weight." A US quarter is a standard coin:
24.26 across, 1.75 thick, 5.67 g (US Mint specs), so a stack of them is a known weight that can be changed a coin at a time.

Two wells side by side, each a stack of up to 18 quarters (102 g a stack, 204 g full). The box on today's pattern: a 3.7 floor with two
M3 x 8 head pockets on the floor's spots at x 0 (under the wall between the wells), nuts under the floor; no pegs, so it prints floor down
with nothing hanging, as the IMU cradle; the top screwed down with two M3 x 10 sunk into end blocks, and a 0.3 gap over a full stack so
the coins can't rattle more than that. A short stack is packed with a printed spacer, or tape.

    python builds/twin/coin_box.py [slice]

Frame: as every box: x along, y across, z up from the floor's underside. * = picked.
"""
import base64, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import numpy as np
import cadquery as cq
import config
from export import write_stl, health
from peg_test import rect, cyl, vol, FLOOR, PITCH
import part_boxes as BX
import pack_corners as PC
import pack_stack as PS
import pack_through as T
import esc_through as ET
import hole_walls as HW
import modular_floor as MF
import overhangs as OH

COIN_D, COIN_T, COIN_G = 24.26, 1.75, 5.67   # US quarter (US Mint)
PER_STACK = 18                               # * coins a well
WELL_D = COIN_D + 0.5                        # * 0.25 a side: a coin drops in flat
WELLS = [(-14.0, 0.0), (14.0, 0.0)]          # * two wells, 3.26 of wall between them
LIP, CB_D = T.LIP, T.CB_D
BOT = LIP + T.CB_DEEP                        # 3.7
FLOOR_TOP = FLOOR + BOT
STACK_H = PER_STACK * COIN_T                 # 31.5
GAP = 0.3                                    # * over a full stack
RIM = BOT + STACK_H + GAP                    # over the floor's top... measured from FLOOR as every box
TOP_Z0 = FLOOR + RIM
HX = abs(WELLS[0][0]) + WELL_D / 2 + BX.T_W   # 28.38
HY = WELL_D / 2 + BX.T_W                      # 14.38
SCREWS = [(0.0, -7.5), (0.0, 7.5)]           # the floor's two spots under the middle wall
PX = HX + PC.PILOT / 2 + 1.4 + 0.05          # the top's screws in end blocks past the wells
END_X = PX + CB_D / 2 + 1.0 + 0.05
TOP_SCREWS = [(-PX, 0.0), (PX, 0.0)]


def box():
    z0, z1 = FLOOR, FLOOR + RIM
    F = rect(-END_X, END_X, -HY, HY, z0, z1).edges('|Z').fillet(2.0)
    for x, y in WELLS:
        F = F.cut(cyl(WELL_D, FLOOR_TOP, z1 + 1, x, y))
        F = F.cut(rect(x - 4.0, x + 4.0, -HY - 1, -WELL_D / 2 + 1.0, FLOOR_TOP + 4.0, z1 + 1))   # * a finger slot to push the stack out
    for x, y in TOP_SCREWS:
        F = F.cut(cyl(PC.PILOT, z1 - PC.PILOT_DEEP, z1 + 1, x, y))
    for x, y in SCREWS:
        F = F.cut(cyl(CB_D, z0 + LIP, FLOOR_TOP + 1.0, x, y)).cut(cyl(T.CLEAR, z0 - 1, z0 + LIP + 0.5, x, y))
    return F


def top():
    z0, z1 = TOP_Z0, TOP_Z0 + BX.LID_T
    Tp = rect(-END_X, END_X, -HY, HY, z0, z1).edges('|Z').fillet(2.0)
    for x, y in TOP_SCREWS:
        Tp = Tp.cut(cyl(T.CLEAR, z0 - 1, z1 + 1, x, y)).cut(cyl(CB_D, z1 - ET.TOP_CB, z1 + 1, x, y))
    return Tp


def coins(n_per_stack=PER_STACK):
    S = None
    for x, y in WELLS:
        c = cyl(COIN_D, FLOOR_TOP, FLOOR_TOP + n_per_stack * COIN_T, x, y)
        S = c if S is None else S.union(c)
    return S


def check():
    ok = True

    def line(what, good, got=''):
        nonlocal ok
        ok &= bool(good)
        print('  %-80s %s %s' % (what, got, 'ok' if good else 'FAIL'))
    B, Tp, C = box(), top(), coins()
    fs = PC.union(PC.screw(x, y, FLOOR + LIP, T.FLOOR_L) for x, y in SCREWS)
    ts = PC.union(PC.screw(x, y, TOP_Z0 + BX.LID_T - ET.TOP_CB, ET.TOP_SCREW) for x, y in TOP_SCREWS)
    for a, b, n in ((B, C, 'box and coins'), (Tp, C, 'top and coins'), (B, Tp, 'box and top'), (fs, B, 'floor screws and box'), (ts, Tp, 'top screws and top'), (fs, C, 'floor screws and coins')):
        v = vol(a, b); line('%s clear' % n, v < 1e-3, '%.3f mm3' % v)
    v = vol(Tp, coins(PER_STACK + 1)); line('control: one more coin a stack meets the top', v > 1e-3, '%.1f mm3' % v)
    v = vol(B, cyl(COIN_D + 0.6, FLOOR_TOP + 0.5, FLOOR_TOP + 5, WELLS[0][0], 0)); line('control: a coin 0.6 wider meets its well', v > 1e-3, '%.1f mm3' % v)
    thread = ET.TOP_SCREW - (BX.LID_T - ET.TOP_CB)
    line('top: M3 x 10 sunk, %.1f of thread in the %.1f pilot' % (thread, PC.PILOT_DEEP), 8.0 <= thread <= PC.PILOT_DEEP - 0.5)
    z1 = FLOOR + RIM
    ok &= not HW.walls(B, [(x, y, PC.PILOT, z1 - PC.PILOT_DEEP, z1) for x, y in TOP_SCREWS], 'box: the top screws\' pilots', wall=1.4, mouth=0.0)
    ok &= not HW.walls(B, [(x, y, CB_D, FLOOR + LIP, FLOOR_TOP) for x, y in SCREWS], 'box: the floor pockets', mouth=0.0)
    ok &= not HW.walls(Tp, [(x, y, CB_D, TOP_Z0 + BX.LID_T - ET.TOP_CB, TOP_Z0 + BX.LID_T) for x, y in TOP_SCREWS], 'top: the head pockets', mouth=0.0)
    print('  %d quarters, %.0f g full; box %.1f x %.1f x %.1f with its top' % (2 * PER_STACK, 2 * PER_STACK * COIN_G, 2 * END_X, 2 * HY, RIM + BX.LID_T))
    return ok


def export():
    paths = {}
    for k, w in (('coin_box', box()), ('coin_top', top().rotate((0, 0, 0), (1, 0, 0), 180))):
        w = w.translate((0, 0, -w.val().BoundingBox().zmin))
        p = os.path.join(BX.PRINT, k + '.stl'); write_stl(w.val().wrapped, p)
        bad = OH.report(p, quiet=True)
        print('  %-9s %s; overhangs: %s' % (k, health(p)[1], '; '.join('z %.1f at (%.0f, %.0f) %.1f mm2' % (o['z'], o['xy'][0], o['xy'][1], o['hang']) for o in bad) or 'none'))
        paths[k] = p
    return paths


if __name__ == '__main__':
    good = check()
    paths = export()
    if 'slice' in sys.argv[1:]:
        r = subprocess.run([sys.executable, os.path.join(config.REPO, 'tools', 'orca.py'), paths['coin_box'], paths['coin_top'], '--draft',
                            '--set', 'enable_support=1', '--set', 'support_on_build_plate_only=1', '--set', 'brim_type=no_brim', '--name', 'coin_box'],
                           capture_output=True, text=True)
        print(r.stdout.strip()[-250:] or r.stderr[-500:])
    print('checks:', 'all pass' if good else 'SOMETHING FAILED')
    sys.exit(0 if good else 1)
