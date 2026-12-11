"""The data behind the "Is the process working" dashboard: weekly and monthly counts from the repo's own records.

    python tools/process_graphs.py        # writes process/audit/out/process_graphs/*.json, one per chart

Each file is {rows, meta}: meta carries this script's own text and the files it read, so a reader can check and rerun it.
Sources: the scored predictions (process/checks/predictions/), the print gate's log (process/checks/gate_log.csv), the
findings ledger (research/data/iterations*.csv) and the printer's job list (process/timeline/prints.csv).
"""
import collections, csv, datetime as dt, glob, json, os, re, sys

import config
sys.path.insert(0, config.CHECKS)
import print_gate

OUT = os.path.join(config.AUDIT, 'out', 'process_graphs')
DATA = os.path.join(config.RESEARCH, 'data')


def week(d):
    d = dt.date.fromisoformat(d[:10])
    return (d - dt.timedelta(days=d.weekday())).isoformat()


def predictions():
    """per week of the predictions file: rows the bench tested (held, partly, failed) and rows it never tested"""
    W = collections.defaultdict(collections.Counter)
    for p in sorted(glob.glob(os.path.join(config.CHECKS, 'predictions', '*.md'))):
        s = open(p, encoding='utf-8').read()
        if '## Scored' not in s:
            continue
        w = week(os.path.basename(p)[:10])
        for line in s.split('## Scored', 1)[1].splitlines():
            c = [x.strip() for x in line.strip('|').split('|')] if line.startswith('|') else []
            n = len(print_gate._nums(c[0])) if len(c) >= 2 else 0
            if not n:
                continue
            r = ' '.join(c[1:]).lower().lstrip('*_ ')
            k = ('untested' if re.match(r'(not |carried|waived)', r) else 'held' if re.match(r'(pass|hit|held|as predicted)', r)
                 else 'failed' if re.match(r'(fail|miss)', r) else 'partly' if re.match(r'(partly|partial|half|just over|hard|mixed)', r) else None)
            if k:
                W[w][k] += n
    rows = []
    for w in sorted(W):
        c = W[w]; tested = c['held'] + c['partly'] + c['failed']
        rows.append(dict(week=w, held=c['held'], partly=c['partly'], failed=c['failed'], untested=c['untested'], tested=tested,
                         held_pct=round(100 * c['held'] / tested) if tested else None))
    return rows, ['process/checks/predictions/*.md (the Scored tables)']


def gate():
    """per week: gate runs that passed, and blocks by what stopped them"""
    W = collections.defaultdict(collections.Counter)
    for r in csv.DictReader(open(os.path.join(config.CHECKS, 'gate_log.csv'), encoding='utf-8')):
        if r['part'].startswith('-') or r['verdict'] not in ('PASS', 'BLOCKED'):
            continue
        c = W[week(r['when'])]
        if r['verdict'] == 'PASS':
            c['passed'] += 1
            continue
        codes = {x.strip()[:1] for x in r['why'].split(';') if x.strip()}
        c['unmeasured' if codes & set('CDEF') else 'order' if codes & set('GI') else 'untested_long' if 'J' in codes else 'other'] += 1
    rows = [dict(week=w, passed=W[w]['passed'], unmeasured=W[w]['unmeasured'], order=W[w]['order'], untested_long=W[w]['untested_long'],
                 other=W[w]['other']) for w in sorted(W)]
    return rows, ['process/checks/gate_log.csv']


def findings():
    """per month: what found each problem. A bench find past a passing check is an escape"""
    M = collections.defaultdict(collections.Counter)
    for f in ('iterations.csv', 'iterations_live.csv'):
        for r in csv.DictReader(open(os.path.join(DATA, f), encoding='utf-8')):
            if not r['found_at']:
                continue
            by = r['found_by'].lower()
            src = 'bench' if ('print' in by or 'bench' in by) else 'check' if any(k in by for k in ('check', 'adversary', 'gate')) else 'review'
            if src == 'bench' and r['check_had_passed'].lower().startswith('yes'):
                src = 'escape'
            M[r['found_at'][:7]][src] += 1
    rows = [dict(month=m, check=M[m]['check'], review=M[m]['review'], bench=M[m]['bench'], escape=M[m]['escape']) for m in sorted(M)]
    return rows, ['research/data/iterations.csv', 'research/data/iterations_live.csv']


def prints():
    """per week: prints that finished and that were stopped, and the grams of plastic"""
    W = collections.defaultdict(collections.Counter)
    for r in csv.DictReader(open(os.path.join(config.TIMELINE, 'prints.csv'), encoding='utf-8')):
        c = W[week(r['date'])]
        c['completed' if r['status'] == 'completed' else 'stopped'] += 1
        c['grams'] += float(r['grams'] or 0)
    rows = [dict(week=w, completed=W[w]['completed'], stopped=W[w]['stopped'], grams=round(W[w]['grams'])) for w in sorted(W)]
    return rows, ['process/timeline/prints.csv (the printer\'s job list)']


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    code = open(os.path.abspath(__file__), encoding='utf-8').read()
    for name, fn in dict(predictions=predictions, gate=gate, findings=findings, prints=prints).items():
        rows, inputs = fn()
        meta = [dict(label='process_graphs.py', value=code, type='code', lang='python'), dict(label='Input', value=', '.join(inputs)),
                dict(label='Made', value=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'))]
        json.dump(dict(rows=rows, meta=meta), open(os.path.join(OUT, name + '.json'), 'w', encoding='utf-8'), indent=1)
        print('%-12s %d rows' % (name, len(rows)), rows[-1])
