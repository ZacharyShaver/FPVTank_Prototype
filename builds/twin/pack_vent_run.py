"""The vented box's long run, CPU only (2026-11-20; the GPU solve crashed the PC that afternoon). Zach: "run what you need
to run youre going to be left alone for a few hours".

  1. the solid box with pyamg + warm starts, checked against the morning's sweep (the GPU multigrid): within 2 % on every
     case, or the rest falls back to the old solver on the CPU;
  2. stress fields of 75 %, all windows and the slit control, for the page (pack_vent.view) and the wall maps;
  3. the slit control's check (pack_vent.control);
  4. the solid and 75 % boxes again on a finer grid (0.6 mm), the spread.

    python builds/twin/pack_vent_run.py      -> out/pack_vent_fields.npz/.json, out/pack_vent_h06.json, out/pack_vent_run.log
"""
import os, sys, json, time
os.environ['FPVTANK_FEM_DEVICE'] = 'cpu'                 # never the GPU
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pack_vent as V
from peg_test import rect
OUT = os.path.dirname(V.JSON)


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def run(name, box, h, store=None):
    t = time.time(); n0 = len(V.SOLVES)
    o, inf = V.hold(box, h, quiet=True)
    s = V.SOLVES[n0:]
    log('%-14s h %.2f  %4.0f s, %d solves, max %d CG steps' % (name, h, time.time() - t, len(s), max(s)),
        {k: round(v['g_crack'], 1) for k, v in o.items()})
    if store is not None:
        key = name.replace(' ', '_').replace('%', 'pc')
        store[key + '__c'] = inf['c'].astype(np.float32)
        for case, f in inf['fields'].items():
            store[key + '__' + case.replace(' ', '_')] = f.astype(np.float32)
    return {k: dict(g=v['g_crack'], where=v['where'], g_nut=v['g_nut']) for k, v in o.items()}


def main():
    R = json.load(open(V.JSON)); base = R['designs'][0]['cases']
    sel = {d['name']: [tuple(w) for w in d['open']] for d in R['designs']}
    T = V.T
    slit = rect(-V.X_ROOM, V.X_ROOM, T.B_ / 2 - 1.0, T.B_ / 2 + V.BX.T_W + 1.0, V.Z_LO, V.Z_LO + 1.0)
    boxes = [('solid', V.vented([])), ('75 %', V.vented(sel['least-loaded 75 %'])),
             ('all windows', V.vented(sel['all windows'])), ('slit control', V.vented([]).cut(slit))]
    store, summ = {}, {}
    V.SOLVER, V.REUSE = 'amg', True
    log('solver: pyamg, warm starts, CPU')
    summ['solid'] = run('solid', boxes[0][1], 0.75, store)
    worst = max(abs(summ['solid'][k]['g'] / base[k]['g_crack'] - 1) for k in base)
    log('parity with the morning sweep: worst %.2f %%  %s' % (100 * worst, 'OK' if worst < 0.02 else 'OFF: falling back to the old solver'))
    if worst >= 0.02:
        V.SOLVER, V.REUSE = 'mg', False; store, summ = {}, {}
        summ['solid'] = run('solid', boxes[0][1], 0.75, store)
    json.dump(dict(solver=V.SOLVER, reuse=V.REUSE, parity_worst=worst), open(os.path.join(OUT, 'pack_vent_solver.json'), 'w'))
    for name, box in boxes[1:]:
        summ[name] = run(name, box, 0.75, store)
        np.savez_compressed(os.path.join(OUT, 'pack_vent_fields.npz'), **store)
        json.dump(summ, open(os.path.join(OUT, 'pack_vent_fields.json'), 'w'), indent=1)
    a, b = 'kicked from -y', 'kicked from +y'
    weaker = summ['slit control'][a]['g'] < 0.9 * summ['solid'][a]['g']
    same = abs(summ['slit control'][b]['g'] / summ['solid'][b]['g'] - 1) < 0.1
    log('control: pack on the slit wall %.0f -> %.0f g (%s); on the other wall %.0f -> %.0f g (%s)  CONTROL %s' % (
        summ['solid'][a]['g'], summ['slit control'][a]['g'], 'weaker' if weaker else 'NOT weaker',
        summ['solid'][b]['g'], summ['slit control'][b]['g'], 'same' if same else 'CHANGED', 'PASS' if weaker and same else 'FAIL'))
    json.dump(dict(weaker=bool(weaker), same=bool(same)), open(os.path.join(OUT, 'pack_vent_control.json'), 'w'))
    h6 = {}
    for name, box in boxes[:2]:
        h6[name] = run(name, box, 0.6)
        json.dump(h6, open(os.path.join(OUT, 'pack_vent_h06.json'), 'w'), indent=1)
    log('DONE')


if __name__ == '__main__':
    main()
