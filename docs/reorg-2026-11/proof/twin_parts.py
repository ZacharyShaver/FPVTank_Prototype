"""Proof check 3: rebuild the print-gate parts into a scratch folder, so the real out/ folder isn't touched while
prints are in flight.

    python docs/reorg-2026-11/proof/twin_parts.py SCRATCH_FOLDER          # every part in the gate's index
    python docs/reorg-2026-11/proof/twin_parts.py SCRATCH_FOLDER --run GENERATOR.py     # one, in this process

Each generator runs as `python generator.py` would: its own lines set sys.path up. The only difference is that
config.TWIN_OUT points at the scratch folder from the moment config is first imported. Then hash_tree.py compares two
such folders. Also prints each part's gate verdict and reason letters, read with print_gate.gate(), which writes
nothing to gate_log.csv.
"""
import builtins, csv, os, runpy, subprocess, sys, pathlib


def run_one(dest, gen):
    """`python gen`, with config.TWIN_OUT = dest"""
    real = builtins.__import__

    def patched(name, *a, **k):
        m = real(name, *a, **k)
        if name == 'config' and hasattr(m, 'TWIN_OUT'):
            m.TWIN_OUT = dest
        return m
    builtins.__import__ = patched
    os.makedirs(os.path.join(dest, 'print'), exist_ok=True)
    sys.argv = [gen]
    sys.path[0] = os.path.dirname(gen)                 # what `python gen` does
    runpy.run_path(gen, run_name='__main__')


if __name__ == '__main__':
    dest = os.path.abspath(sys.argv[1])
    if '--run' in sys.argv:
        run_one(dest, os.path.abspath(sys.argv[sys.argv.index('--run') + 1]))
        sys.exit(0)
    REPO = str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()))
    sys.path.insert(0, os.path.join(REPO, 'tools'))
    import config
    checks = getattr(config, 'CHECKS', os.path.join(REPO, 'checks'))
    index = list(csv.DictReader(open(os.path.join(checks, 'measures', 'index.csv'), encoding='utf-8', newline='')))
    sys.path.insert(0, checks)
    import print_gate
    for r in index:
        gen = os.path.join(REPO, r['generator'])
        p = subprocess.run([sys.executable, os.path.abspath(__file__), dest, '--run', gen], capture_output=True, text=True)
        bad = print_gate.gate(r['part'])[0]
        print('%-16s build exit %d   gate %s %s' % (r['part'], p.returncode, 'PASS' if not bad else 'BLOCKED',
                                                  ''.join(sorted({b.split()[0] for b in bad}))), flush=True)
        if p.returncode:
            print('   ' + (p.stderr.strip().split('\n') or [''])[-1][:200])
