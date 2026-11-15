"""Proof check 4: which file does each repo import resolve to, in every script?

Six module names exist in more than one folder (build, concept, export, probe, snap, surrogate), so sys.path order decides
which file an import gets. A reorg must not change that. This records it before and after.

    python docs/reorg-2026-11/proof/importmap.py save BEFORE.json
    python docs/reorg-2026-11/proof/importmap.py saveload LOADED_BEFORE.json       # really import each guarded script
    python docs/reorg-2026-11/proof/importmap.py diff BEFORE.json AFTER.json [--map old/=new/ ...]
    python docs/reorg-2026-11/proof/importmap.py one SCRIPT [--source OTHER.py]     # one script, as JSON

For each script it runs, in a fresh process, only the lines that build sys.path: path constants, sys.path lines, standard
library imports and `import config` (which adds folders itself). Every other import is looked up, not run. It records:
  seq    each top-level import of a repo module, in order, with the file it resolves to at that moment;
  late   the same for imports inside functions, looked up once every sys.path line has run;
  final  where every repo module name would resolve once the script has set its path up;
  path   the repo folders on sys.path, in order.
--map rewrites old path prefixes in the first file, for comparing across a move.
--source reads the script's text from another file but keeps its real location: the control (reorder two lines).
"""
import ast, importlib.util, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.isfile(os.path.join(REPO, 'tools', 'config.py')):
    REPO = os.path.dirname(REPO)
SKIP = ('archive/v1-2024/', 'builds/archive/v1-2024/', 'docs/reorg-2026-11/proof/')       # 2024 microcontroller code, before and after the move; this folder
PATHISH = ('__file__', 'os.path', 'pathlib', 'config.')


def tracked():
    out = subprocess.run(['git', 'ls-files', '*.py'], capture_output=True, text=True, cwd=REPO).stdout.split('\n')
    return [f for f in out if f and not f.startswith(SKIP)]


def rel(p):
    try:
        r = os.path.relpath(os.path.realpath(p), os.path.realpath(REPO))
    except ValueError:
        return None
    return None if r.startswith('..') else r.replace(os.sep, '/')


def origin(name):
    try:
        spec = importlib.util.find_spec(name)
    except Exception as e:
        return 'ERROR ' + type(e).__name__
    if spec is None:
        return None
    o = spec.origin or (list(spec.submodule_search_locations or [None])[0])
    return rel(o) if o else None


def tops(node):
    if isinstance(node, ast.Import):
        return [a.name.split('.')[0] for a in node.names]
    if isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
        return [node.module.split('.')[0]]
    return []


def one(script, source=None):
    script = os.path.abspath(script)
    src = open(source or script, encoding='utf-8', errors='replace').read()
    tree = ast.parse(src)
    files = tracked()
    names = {os.path.basename(f)[:-3] for f in files if not f.endswith('__init__.py')}
    names |= {os.path.basename(os.path.dirname(f)) for f in files if f.endswith('__init__.py')}
    std = set(sys.stdlib_module_names)
    sys.argv = [script]
    sys.path[0] = os.path.dirname(script)                      # what `python script.py` does
    g = {'__file__': script, '__name__': '__importmap__'}
    seq, skipped, late = [], [], []

    def run(node):
        try:
            exec(compile(ast.Module(body=[node], type_ignores=[]), script, 'exec'), g)
        except BaseException as e:
            skipped.append('%s: %s' % ((ast.get_source_segment(src, node) or '')[:70], type(e).__name__))

    top = set()
    for node in tree.body:
        top.add(id(node))
        seg = ast.get_source_segment(src, node) or ''
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for t in tops(node):
                if t in names:
                    seq.append([t, origin(t)])
            if isinstance(node, ast.Import):
                for a in node.names:                           # run the standard-library and config parts, one alias at a time
                    if a.name.split('.')[0] in std or a.name == 'config':
                        run(ast.fix_missing_locations(ast.copy_location(ast.Import(names=[a]), node)))
            elif tops(node) and (tops(node)[0] in std or tops(node)[0] == 'config'):
                run(node)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        elif 'sys.path' in seg or (isinstance(node, (ast.Assign, ast.AnnAssign)) and any(k in seg for k in PATHISH)):
            run(node)
    for node in ast.walk(tree):                                # sys.path lines inside functions, then the imports there
        if id(node) not in top and isinstance(node, (ast.Expr, ast.Assign, ast.AugAssign)) and 'sys.path' in (ast.get_source_segment(src, node) or ''):
            run(node)
    for node in ast.walk(tree):
        if id(node) not in top and isinstance(node, (ast.Import, ast.ImportFrom)):
            for t in tops(node):
                if t in names:
                    late.append([t, origin(t)])
    final = {n: o for n in sorted(names) for o in [origin(n)] if o}
    path = []
    for p in sys.path:
        r = rel(p) if p else None
        if r is not None and r not in path:
            path.append(r)
    return dict(seq=seq, late=late, final=final, path=path, skipped=skipped)


def load(script):
    """really import the script (its `if __name__ == '__main__'` block doesn't run) and list every repo file it loaded.
    This sees what the lookup above can't: an imported module that changes sys.path itself."""
    import io, contextlib, runpy
    script = os.path.abspath(script)
    sys.argv = [script]
    sys.path[0] = os.path.dirname(script)
    err = None
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        try:
            runpy.run_path(script, run_name='__loaded__')
        except BaseException as e:
            err = type(e).__name__
    mods = {}
    for n, m in list(sys.modules.items()):
        f = getattr(m, '__file__', None)
        r = rel(f) if f else None
        if r and not r.startswith('docs/reorg-2026-11/'):
            mods[n] = r
    return dict(final=mods, seq=[], late=[], path=[], **({'error': err} if err else {}))


def guarded():
    return [f for f in tracked() if '__name__' in open(os.path.join(REPO, f), encoding='utf-8', errors='replace').read()]


def save(dest, mode='one'):
    files = tracked() if mode == 'one' else guarded()

    def job(f):
        try:
            r = subprocess.run([sys.executable, os.path.abspath(__file__), mode, os.path.join(REPO, f)],
                               capture_output=True, text=True, timeout=300, cwd=REPO)
            return f, json.loads(r.stdout.strip().split('\n')[-1])
        except Exception as e:
            return f, dict(error=type(e).__name__)
    with ThreadPoolExecutor(10) as ex:
        out = dict(ex.map(job, files))
    json.dump(out, open(dest, 'w'), indent=0, sort_keys=True)
    bad = [f for f, v in out.items() if 'error' in v]
    print('%d scripts mapped, %d could not be read%s' % (len(out), len(bad), ': ' + ', '.join(bad) if bad else ''))


def remap(x, pairs):
    if isinstance(x, str):
        for a, b in pairs:
            if x.startswith(a):
                return b + x[len(a):]
        return x
    if isinstance(x, list):
        return [remap(i, pairs) for i in x]
    if isinstance(x, dict):
        return {remap(k, pairs): remap(v, pairs) for k, v in x.items()}
    return x


def diff(a, b, pairs):
    A, B = remap(json.load(open(a)), pairs), json.load(open(b))
    differ, pathonly = [], 0
    for f in sorted(set(A) | set(B)):
        x, y = A.get(f), B.get(f)
        if x is None or y is None:
            differ.append((f, 'only in the %s map' % ('first' if y is None else 'second')))
            continue
        for k in ('seq', 'late', 'final', 'error'):
            if x.get(k) != y.get(k):
                if k == 'final':
                    ch = ['%s: %s -> %s' % (n, x['final'].get(n), y['final'].get(n)) for n in sorted(set(x['final']) | set(y['final']))
                          if x['final'].get(n) != y['final'].get(n)]
                else:
                    ch = ['%s -> %s' % (x.get(k), y.get(k))]
                differ.append((f, '%s  %s' % (k, '; '.join(ch)[:300])))
        if x.get('path') != y.get('path'):
            pathonly += 1
    print('%d scripts compared: %d resolve an import differently; %d have a different sys.path order' % (len(set(A) | set(B)), len({f for f, _ in differ}), pathonly))
    for f, why in differ:
        print('  %s: %s' % (f, why))
    return not differ


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'one':
        print(json.dumps(one(a[1], a[a.index('--source') + 1] if '--source' in a else None)))
    elif a[0] == 'load':
        r = load(a[1])
        sys.__stdout__.write(json.dumps(r) + '\n')
    elif a[0] == 'save':
        save(a[1])
    elif a[0] == 'saveload':                                   # the same file format, from real imports of guarded scripts
        save(a[1], 'load')
    elif a[0] == 'diff':
        pairs = [tuple(p.split('=', 1)) for p in a[a.index('--map') + 1:]] if '--map' in a else []
        sys.exit(0 if diff(a[1], a[2], pairs) else 1)
