"""The mule on the gauges (2026-11-27): motors inside (B) or in pods outside (C), each with every box packed where it fits.

Zach, choosing between B and C: "Lets make a sim for fitting whichever decsion im leaning b or c", then "Fit, then drive". The
robots come from builds/twin/mule_fit.py (out/mule_specs.pkl): the boxes as drawn and packed, the floor, the motors and brackets
or pods at the listing's sizes, the listing's 65 mm wheels, the sim's 37 mm gearmotor at 2S. B's Pi box has no place on its
floor, so it rides on a shelf over one end. 'C low' is C with its floor at B's height: B against C low reads the width alone.

The real test (CLAUDE.md, "the sim stays within reach of a test"): the mule built as the chosen option, on the bench once the 330s
and the wheels arrive: a turn in place, the step, a side slope, a push, and falls onto a soft floor, with the battery out.

    python sim/gauges/mule.py run      # every design 5 reads (noisy.py's), the controls; resumes -> out/mule/rows.pkl
    python sim/gauges/mule.py table    # -> out/mule/mule.json (the fit page reads it)

Reads (noisy.py): drawn; reseed (the same robot on other seeds: the noise floor); nose, tail, weak (built slightly wrong). A
design's reading is the worst of the three wrong builds, beside the drawn one. Controls: the box reads as the noisy run read it on
the same seeds (the gauges run as before), and B with 1 kg high on its top reads lower on the hills (the mass layout reaches the sim).
"""
import os, sys, json, time, pickle
os.environ.setdefault('SCORPION_CAP', 'capability_tow')                   # noisy.py's run; capability.py reads it
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
from multiprocessing import Pool
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
import config, stamp
import noisy as N, card, gauges as GG, hills as H

OUT = os.path.join(config.GAUGES_OUT, 'mule')
SPECS = os.path.join(config.TWIN_OUT, 'mule_specs.pkl')
DESIGNS = ('B', 'C', 'C low')
K0 = 40                                                                   # seed offset: clear of noisy.ORDER's designs
WORKERS = int(os.environ.get('SCORPION_WORKERS', 28))


def copies():
    sp = pickle.load(open(SPECS, 'rb')); cs = []
    for k, name in enumerate(DESIGNS):
        for read in N.READS:
            s = sp[name] if read in ('drawn', 'reseed') else N.wonky(sp[name], name, **N.COPIES[read])
            cs.append(dict(design=name, k=K0 + k, read=read, sp=dict(s, name=name)))
    box = GG.roster(True)[0][0]
    cs.append(dict(design='Box', k=N.ORDER.index('Box'), read='drawn', sp=dict(box, name='Box')))        # the noisy run's seeds
    B = sp['B']; heavy = H.add_mass(B, 1000.0, (float(B['com'][0]), 0.0, float(B['height']) - 20.0), 'B, 1 kg high on top')
    cs.append(dict(design='B, 1 kg high on top', k=K0, read='drawn', sp=heavy))                       # B's seeds
    return cs


def run():
    os.makedirs(OUT, exist_ok=True); path = os.path.join(OUT, 'rows.pkl'); cs = copies(); J = N.jobs(cs, GG.N_DROP, card.N_TRY)
    stamp.check(path); done = {a for a, _ in N.load(path)}; todo = [a for a in J if a not in done]
    print(f'{len(cs)} reads: {len(J)} jobs, {len(todo)} to do, {WORKERS} workers', flush=True); t0 = time.time()
    with Pool(WORKERS, initializer=N._finit, initargs=([c['sp'] for c in cs], card.N_TRY)) as pool, open(path, 'ab') as fh:
        for n, (a, r) in enumerate(pool.imap_unordered(card.job, todo, chunksize=1), 1):
            pickle.dump((a, r), fh); fh.flush()
            if n % 200 == 0 or n == len(todo):
                print(f'{n}/{len(todo)} jobs, {(time.time() - t0) / 60:.1f} min, about {(time.time() - t0) * (len(todo) - n) / n / 60:.0f} min left', flush=True)
    table()


def table():
    path = os.path.join(OUT, 'rows.pkl'); cs = copies(); J = N.jobs(cs, GG.N_DROP, card.N_TRY); R = N.load(path); by = {}
    for a, r in R:
        by.setdefault(a[1], []).append((a, r))
    want = {}
    for a in J:
        want[a[1]] = want.get(a[1], 0) + 1
    rows = {}
    for i, c in enumerate(cs):
        if len(by.get(i, [])) == want[i]:
            rows.setdefault(c['design'], {})[c['read']] = N.reading(by[i], i, c['sp'], card.N_TRY)
    for name, rr in rows.items():
        if all(k in rr for k in N.COPIES):
            rr['worst'] = {g: N.better(g, sg, N.better(g, sg, rr['nose'][g], rr['tail'][g]), rr['weak'][g]) for g, sg in N.GAUGES}
    old = json.load(open(os.path.join(config.GAUGES_OUT, 'noisy', 'rows.json')))['designs']['Box']['drawn']
    ctl = []
    if 'Box' in rows:
        got = rows['Box']['drawn']
        ctl.append(dict(claim='the box reads as the noisy run read it, same seeds', a=got, b=old,
                        ok=all((got[g] is None and old[g] is None) or (got[g] is not None and old[g] is not None and abs(got[g] - old[g]) < 1e-6) for g in old)))
    if 'B, 1 kg high on top' in rows and 'B' in rows and 'drawn' in rows['B']:
        h, b = rows['B, 1 kg high on top']['drawn'], rows['B']['drawn']
        ctl.append(dict(claim='B with 1 kg high on its top reads lower on the hills, up and down', a=(h['h_up'], h['h_down']), b=(b['h_up'], b['h_down']),
                        ok=h['h_up'] < b['h_up'] and h['h_down'] < b['h_down']))
    sp = pickle.load(open(SPECS, 'rb'))
    dims = {k: dict(mass=v['mass'], length=v['length'], width=v['width'], height=v['height'], belly=v['belly'], com=[float(x) for x in v['com']],
                    notes=v['notes']) for k, v in sp.items()}
    json.dump(dict(designs={k: v for k, v in rows.items() if k in DESIGNS}, controls=ctl, dims=dims, gauges=[g for g, _ in N.GAUGES],
                   errors=dict(CG_X=N.CG_X, CG_Y=N.CG_Y, CG_Z=N.CG_Z, MASS=N.MASS, DRIVE=N.DRIVE, TYRE=N.TYRE)),
              open(os.path.join(OUT, 'mule.json'), 'w'), indent=1, default=float)
    fmt = lambda g, v: 'none' if v is None else (f'{v:.2f}' if g == 'up' else f'{v:.0f}' if g in ('climb', 'turn') else f'{v:g}')
    for name, r in rows.items():
        print(f'\n{name}\n  ' + ' ' * 7 + ''.join(f'{g:>8s}' for g, _ in N.GAUGES))
        for k in N.READS + ('worst',):
            if k in r:
                print(f'  {k:7s}' + ''.join(f'{fmt(g, r[k][g]):>8s}' for g, _ in N.GAUGES))
    for c in ctl:
        print(('PASS ' if c['ok'] else 'FAIL ') + c['claim'], c['a'], 'against', c['b'])


if __name__ == '__main__':
    {'run': run, 'table': table}[sys.argv[1]]()
