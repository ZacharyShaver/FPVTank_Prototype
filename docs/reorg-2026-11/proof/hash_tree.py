"""sha256 of every file under a folder -> a manifest; or compare a folder with a saved manifest.

    python hash_tree.py save FOLDER MANIFEST.json
    python hash_tree.py diff FOLDER MANIFEST.json     # same, changed, new, gone; lists what changed
"""
import hashlib, json, os, sys


def tree(folder):
    out = {}
    for d, _, fs in os.walk(folder):
        for f in fs:
            p = os.path.join(d, f)
            h = hashlib.sha256()
            with open(p, 'rb') as fh:
                for b in iter(lambda: fh.read(1 << 20), b''):
                    h.update(b)
            out[os.path.relpath(p, folder).replace(os.sep, '/')] = [h.hexdigest(), os.path.getmtime(p)]
    return out


if __name__ == '__main__':
    cmd, folder, man = sys.argv[1:4]
    now = tree(folder)
    if cmd == 'save':
        json.dump(now, open(man, 'w'), indent=0)
        print('saved', len(now), 'files')
    else:
        was = json.load(open(man))
        same = [k for k in now if k in was and was[k][0] == now[k][0]]
        rewritten = [k for k in same if now[k][1] != was[k][1]]
        changed = sorted(k for k in now if k in was and was[k][0] != now[k][0])
        new = sorted(k for k in now if k not in was)
        gone = sorted(k for k in was if k not in now)
        print('same %d (of which rewritten with identical bytes: %d), changed %d, new %d, gone %d'
              % (len(same), len(rewritten), len(changed), len(new), len(gone)))
        for name, L in (('changed', changed), ('new', new), ('gone', gone)):
            for k in L[:60]:
                print('  %-8s %s' % (name, k))
