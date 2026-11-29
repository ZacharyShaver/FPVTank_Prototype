"""The 0.6 mm grid repeat, again (2026-11-20 night). The first repeat (pack_vent_run.py step 4) put the pack's push on 76 stray
nodes on the -y wall (check_failures C29), and its solid box read 14 g one side and 35 g the other though it is mirror-symmetric.
With the wall-face fix: the solid and 75 % boxes at h 0.6, a CG cap of 1500, each case's last solve's CG steps logged, and the
solid's two side hits checked against each other (the symmetry control: within 5 %, or the grid isn't to be trusted).

    python builds/twin/pack_vent_run06.py   -> out/pack_vent_h06.json, appends to out/pack_vent_run.log
"""
import os, sys, json, time
os.environ['FPVTANK_FEM_DEVICE'] = 'cpu'                 # never the GPU
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pack_vent as V
OUT = os.path.dirname(V.JSON)


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def main():
    R = json.load(open(V.JSON)); sel = {d['name']: [tuple(w) for w in d['open']] for d in R['designs']}
    V.SOLVER, V.REUSE, V.MAXIT = 'amg', True, 1500
    log('0.6 repeat with the wall-face fix: pyamg, warm starts, CG cap 1500, CPU')
    h6 = {}
    for name, box in (('solid', V.vented([])), ('75 %', V.vented(sel['least-loaded 75 %']))):
        t = time.time(); n0 = len(V.SOLVES)
        o, _ = V.hold(box, 0.6, quiet=True)
        s = V.SOLVES[n0:]
        log('%-6s h 0.60  %4.0f s, %d solves, %d at the cap' % (name, time.time() - t, len(s), sum(x >= V.MAXIT for x in s)),
            {k: (round(v['g_crack'], 1), v['final_its']) for k, v in o.items()})
        h6[name] = {k: dict(g=v['g_crack'], where=v['where'], g_nut=v['g_nut'], final_its=v['final_its']) for k, v in o.items()}
        json.dump(h6, open(os.path.join(OUT, 'pack_vent_h06.json'), 'w'), indent=1)
    a, b = h6['solid']['kicked from -y']['g'], h6['solid']['kicked from +y']['g']
    ok = abs(a / b - 1) < 0.05
    log('symmetry control: solid side hits %.1f / %.1f g  %s' % (a, b, 'PASS' if ok else 'FAIL'))
    h6['symmetry_ok'] = bool(ok); json.dump(h6, open(os.path.join(OUT, 'pack_vent_h06.json'), 'w'), indent=1)
    log('DONE 0.6')


if __name__ == '__main__':
    main()
