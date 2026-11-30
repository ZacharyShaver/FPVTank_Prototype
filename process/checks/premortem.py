"""Pre-mortem: the past failures that match a part's interfaces, before it is drawn (2026-11-29).

Zach asked what would let fewer faults escape. The lessons exist, but they come back only when someone happens to
recall them; a fault kind that recurs (screwdriver access: lesson 09-18, then P10 on 10-03) was a recall failure. This
reads the findings, the check failures and the lesson files, and lists the ones that match each interface kind named.

    python process/checks/premortem.py screw-pla turning wire drop     # one or more kinds
    python process/checks/premortem.py --list                          # the kinds and what they match
    python process/checks/premortem.py --control                       # a planted finding must be found under its kind

Matching is by words, so it over-reports: read the list, keep what applies. Edits nothing.
"""
import csv, glob, os, re, sys, pathlib
sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
import config  # noqa: E402  (the root, by walking up)

ROOT = str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()))
KINDS = {   # interface kind: words in a finding, a check failure or a lesson that mean it applies
    'screw-pla':  r'thread|tap|pilot|screw.{0,30}(loosen|strip|turn|reuse|pla)|insert|nut',
    'screw-metal': r'set screw|grub|threadlock|m3 .*metal|gearbox face',
    'shaft':      r'shaft|spline|coupling|d-flat|flat\b|horn',
    'turning':    r'bearing|race|journal|hub|drum|gear|pan\b|play|friction|finicky|spin',
    'driver':     r'driver|screwdriver|allen|hex key|access|reach the screw|room to drive|drive the screw|could not reach',
    'assembly':   r'assembl|insert(ed|ion)|seated|order|get in|path|slide in|pass(es)? (the|a) hole',
    'post':       r'\bpost|boss|standoff|stub|finger|root|snapp',
    'drop':       r'drop|kick|impact|fall|land|shake|upside down',
    'force':      r'force|load|torque|squeez|warp|bow|slid|clamp|tight',
    'print-noise': r'print noise|peg|friction|loose|too tight|wiggle|tolerance|0\.\d mm',
    'flat-print': r'warp|lift|corner|adhesion|brim|plate|bridge|sag|overhang|support',
    'wire':       r'wire|lead|cable|ribbon|plug|jumper|socket|connector|dupont',
    'heat':       r'heat|hot|temperat|throttl|vent|melt|soften',
    'real-part':  r'listing|datasheet|photo|typical|model had|not modelled|guess|caliper',
    'align':      r'align|parallel|coplanar|square|wobble|drift|offset|centre',
}


def rows(path):
    return list(csv.DictReader(open(path, encoding='utf-8'))) if os.path.exists(path) else []


def corpus(root=ROOT):
    out = []
    for f in ('iterations.csv', 'iterations_live.csv'):
        for r in rows(os.path.join(root, 'research', 'data', f)):
            out.append((r['id'], r['found_at'][:10], r.get('subsystem', ''), r['finding'] + ' || ' + r.get('fix', '')))
    for r in rows(os.path.join(root, 'research', 'data', 'check_failures.csv')):
        out.append((r['id'], r['date'], r['check'], r['failure'] + ' || ' + r['fix']))
    for f in sorted(glob.glob(os.path.join(root, 'process', 'lessons', '2*.md'))):
        t = open(f, encoding='utf-8').read()
        out.append(('lesson', os.path.basename(f)[:10], os.path.basename(f)[11:-3], t[:1500]))
    return out


def match(kinds, items):
    found = {}
    for k in kinds:
        rx = re.compile(KINDS[k], re.I)
        found[k] = [it for it in items if rx.search(it[3]) or rx.search(it[2])]
    return found


def control():
    plant = ('X1', '2026-01-01', 'planted', 'the coupling set screw slipped on the D-flat under stall torque')
    hit = match(['shaft', 'screw-metal', 'force'], [plant])
    ok = all(hit[k] for k in hit)
    miss = match(['heat'], [plant])['heat']
    print('control: the planted shaft fault is found under shaft, screw-metal and force: %s; not under heat: %s' % (ok, not miss))
    return ok and not miss


def main(argv):
    if '--list' in argv:
        for k, v in KINDS.items():
            print('%-12s %s' % (k, v))
        return 0
    if '--control' in argv:
        return 0 if control() else 1
    kinds = [a for a in argv if not a.startswith('-')]
    bad = [k for k in kinds if k not in KINDS]
    if bad or not kinds:
        print('kinds: ' + ', '.join(KINDS) + ('' if not bad else '   (unknown: %s)' % ', '.join(bad)))
        return 1
    for k, items in match(kinds, corpus()).items():
        print('=== %s: %d' % (k, len(items)))
        for i, d, where, text in items:
            print('  %-6s %s  %-34s %s' % (i, d, where[:34], re.sub(r'\s+', ' ', text)[:150]))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
