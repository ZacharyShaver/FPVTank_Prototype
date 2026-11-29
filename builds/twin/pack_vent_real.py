"""The vented pack box's stress, rerun with the walls and infill it really prints with (2026-11-22).

Zach, 2026-11-22, on whether the stress test treats a part as solid: "yes rerun it on the gpu". fem.py's printed model takes everything
within WALL of a surface as solid PLA and the rest as infill at INFILL_E of its stiffness: WALL 1.6 (4 walls) and a 15 % gyroid. The boxes
print on the draft settings (tools/orca.py DRAFT): 2 walls (about 0.84), 3 top and 3 bottom layers (0.6 each), 10 % grid infill.

Three solves, each saved as it finishes (a run on 11-20 was lost to a restart before it saved anything):
  1  the solid tall box with today's 8.5 posts, fem.py's old numbers      (the baseline: what the 11-20 run would read on these posts)
  2  the same box, the real print settings                                 (what the settings alone change)
  3  the vented box as it will print (the sim's 75 %), the real settings   (the number that goes on the page)

    python builds/twin/pack_vent_real.py          # on the CPU (pyamg); out/pack_vent_real.json

Real settings, picked from the slicer's: WALL 0.8 (2 x 0.42 perimeters; the 0.6 skins are close and the model has one depth);
INFILL_E 0.032 (10 % grid, scaled from fem.py's 0.06 at 15 % as density^1.5)*, INFILL_M 0.10. One crack stress, 25 MPa, in every
direction, as before: which way the layers run is still not modelled (the bar test, tabled 11-22, was to measure it).
"""
import json, os, sys, time
os.environ.setdefault('FPVTANK_FEM_DEVICE', 'cpu')   # Zach: "or cpu idgaf whatever is faster": the CPU pyamg solve (about 30 min a box, matched the GPU 11-20) over the GPU that crashed the PC
HERE = os.path.dirname(os.path.abspath(__file__))
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
sys.path.insert(0, HERE)
import config
import pack_vent_box as PVB          # the tall box with today's posts (it patches pack_through's numbers)
import pack_vent as PV
import fem as FE

OUT = os.path.join(config.TWIN_OUT, 'pack_vent_real.json')
OLD = dict(WALL=FE.WALL, INFILL_E=FE.INFILL_E, INFILL_M=FE.INFILL_M)
REAL = dict(WALL=0.8, INFILL_E=0.032, INFILL_M=0.10)


def set_print(p):
    FE.WALL, FE.INFILL_E, FE.INFILL_M = p['WALL'], p['INFILL_E'], p['INFILL_M']


def summary(cases):
    return {k: dict(g=round(v['g_crack'], 1), where=v['where'], g_nut=None if v['g_nut'] == float('inf') else round(v['g_nut'], 1)) for k, v in cases.items()}


def main(h=0.75):
    PV.SOLVER, PV.REUSE = 'amg', True
    res = json.load(open(OUT)) if os.path.exists(OUT) else {}
    runs = [('solid, old print model', PVB.T.box(PVB.T.SCREWS, skin=False), OLD),
            ('solid, real print settings', PVB.T.box(PVB.T.SCREWS, skin=False), REAL),
            ('vented 75 %, real print settings', PVB.PV.vented(PVB.kept()), REAL)]
    for name, box, p in runs:
        if name in res:
            print('have %s: weakest %.1f g' % (name, min(c['g'] for c in res[name]['cases'].values())))
            continue
        set_print(p)
        t = time.time()
        print('%s (WALL %.2f, infill %.3f of PLA) ...' % (name, p['WALL'], p['INFILL_E']), flush=True)
        cases, info = PV.hold(box, h)
        res[name] = dict(print=p, box_g=round(info['box_g'], 1), cases=summary(cases), seconds=round(time.time() - t))
        json.dump(res, open(OUT, 'w'), indent=1)
        w = min(res[name]['cases'].items(), key=lambda kv: kv[1]['g'])
        print('  done in %.0f s: box %.1f g; weakest %s at %.1f g (%s)' % (time.time() - t, info['box_g'], w[0], w[1]['g'], w[1]['where']), flush=True)
    return res


if __name__ == '__main__':
    main()
