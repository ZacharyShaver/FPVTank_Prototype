"""Proof check 6, and the tool that did the rewrite: old folder paths in the live files become the new ones.

    python docs/reorg-2026-11/proof/pathmap.py scan            # old paths still written in live files: must be 0
    python docs/reorg-2026-11/proof/pathmap.py scan --review   # also list look-alikes it left alone ("checks/controls")
    python docs/reorg-2026-11/proof/pathmap.py apply           # rewrite them (phase 2 ran this once)

An old path is one of the moved folders at the start of a path: `twin/pack_stack.py`, not `builds/twin/...` and not
`head-v2/checks/...` for `checks/`. To tell a path from prose ("gauges/knobs"), what follows the folder must exist in
the moved folder, or be empty, a wildcard or a placeholder.

Dated records keep the paths they were written with (EXEMPT): the decision log, lessons, audits, predictions, the gate
log, the research data, old hand-offs. PLAN.md's table is their old-to-new map.
"""
import fnmatch, os, re, subprocess, sys, pathlib

REPO = str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()))
DIRS = {'head-v2': 'builds/head-v2', 'chassis-v1': 'builds/chassis-v1', 'chassis-v2': 'builds/chassis-v2', 'twin': 'builds/twin',
        'archive': 'builds/archive', 'gauges': 'sim/gauges', 'oneclick': 'sim/oneclick', 'checks': 'process/checks'}
DOCS = {'docs/measure-sheets': 'process/measure-sheets', 'docs/decisions.md': 'process/decisions.md', 'docs/lessons': 'process/lessons',
        'docs/audit': 'process/audit', 'docs/timeline': 'process/timeline'}
PAT = re.compile(r'(?<![\w/\\.-])(?:(%s)|(%s)/([\w.*<>{}%%-]*))' % ('|'.join(re.escape(k) for k in DOCS), '|'.join(re.escape(k) for k in DIRS)))
TEXT = ('.py', '.md', '.txt', '.bat', '.json', '.csv', '.html', '.js', '.css', '.svg', '.gitignore')
EXEMPT = ['process/decisions.md', 'process/lessons/2*', 'process/audit/*', 'process/checks/predictions/*', 'process/checks/gate_log.csv',
          'process/checks/backtests/2026-10-24-adversary-P23/*', 'process/timeline/*.csv', 'docs/reorg-2026-09/*', 'docs/reorg-2026-11/*',
          'docs/superpowers/*', 'builds/archive/*', 'builds/head-v2/NOTES.md', 'builds/head-v2/generator/*.md', 'builds/chassis-v2/HANDOFF.md',
          'research/data/*', 'research/results/*', 'research/paper/*', 'research/tumble/audit/*', 'research/tumble/*.md', 'research/*.log',
          'tools/tests/test_leakscan.py']


def live():
    out = subprocess.run(['git', 'ls-files'], capture_output=True, text=True, cwd=REPO).stdout.split('\n')
    return [f for f in out if f and (f.endswith(TEXT) or f == '.gitignore') and not any(fnmatch.fnmatch(f, g) for g in EXEMPT)]


def is_path(folder, seg):
    """does `folder/seg...` name something in the moved folder (or the folder itself, a wildcard, a placeholder)?"""
    if seg == '' or any(c in seg for c in '*<>{}%') or seg.isupper():
        return True
    base = os.path.join(REPO, DIRS[folder])
    if os.path.exists(os.path.join(base, seg)):
        return True
    if seg.endswith('.') and os.path.exists(os.path.join(base, seg.rstrip('.'))):         # a path at the end of a sentence
        return True
    return os.path.exists(os.path.join(base, seg.split('.')[0] + '.py'))                  # `gauges/body.parts`: a function in body.py


def rewrite(text, review=None):
    n = [0]

    def sub(m):
        if m.group(1):
            n[0] += 1
            return DOCS[m.group(1)]
        folder, seg = m.group(2), m.group(3)
        if is_path(folder, seg):
            n[0] += 1
            return '%s/%s' % (DIRS[folder], seg)
        if review is not None:
            review.append(m.group(0))
        return m.group(0)
    return PAT.sub(sub, text), n[0]


if __name__ == '__main__':
    mode = sys.argv[1]
    total, files, review = 0, 0, []
    for f in live():
        p = os.path.join(REPO, f)
        if os.path.getsize(p) > 4_000_000:
            continue
        try:
            s = open(p, 'rb').read().decode('utf-8')
        except UnicodeDecodeError:
            continue
        r = []
        t, n = rewrite(s, r)
        review += ['%s: %s' % (f, x) for x in r]
        if n:
            total += n
            files += 1
            if mode == 'apply':
                open(p, 'wb').write(t.encode('utf-8'))
            elif '--list' in sys.argv:
                print('%4d  %s' % (n, f))
    print('%s: %d old paths in %d live files' % ('rewrote' if mode == 'apply' else 'found', total, files))
    if '--review' in sys.argv:
        import collections
        c = collections.Counter(x.split(': ', 1)[1] for x in review)
        print('left alone (what follows is not in the moved folder): %d' % len(review))
        for k, v in c.most_common():
            print('  %3d  %s   e.g. %s' % (v, k, next(x.split(': ')[0] for x in review if x.endswith(': ' + k))))
    if mode == 'scan':
        sys.exit(1 if total else 0)
