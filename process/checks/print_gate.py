"""The print gate: a part doesn't go to the printer until the numbers it has to fit were measured on the real thing.

    python process/checks/print_gate.py PART              # PASS or BLOCKED with every reason; exits 1 when BLOCKED
    python process/checks/print_gate.py PART --sheet      # what a measurement sheet has to ask Zach for
    python process/checks/print_gate.py --control         # plant one fault of each kind; every one must block
    python process/checks/print_gate.py --all             # every part in the index

Zach, 2026-11-14: "we need to gate it to ENSURE that the right things are measured before we go to a print ... i am not
giving you enough information to make prints that fit reality ... gate prints on real measurements if they require them".
`tools/k2.py start` runs this and refuses a BLOCKED part. It fails closed: no manifest, an unknown source or a missing file
is BLOCKED, never a pass.

A part's manifest is `process/checks/measures/PART.csv`, one row per number or fact the design rests on:

    key        a short name
    real_part  the owned thing the row describes (pack, ESC, Pi box). Blank for a printed joint, a screw fit or a design choice
    aspect     outline | exits | proud | orientation | photo (asked of every real part), or joint | fastener | other
    value      the number or fact ("none" is an answer)
    source     caliper | his model | tested fit | his word      trusted
               under test                                       trusted only for a printed joint, and only with a prediction (#n)
               photo | listing | estimate | guess               not trusted: read off a picture, a web page, his "about", or picked
               drawn                                            a free design choice that touches nothing real
    fit        yes if a wrong value means the print doesn't fit or doesn't hold; no otherwise
    evidence   his words and the date, the sheet, the file, or the prediction
    waiver     Zach's own words and the date. Only he grants one; it lets that row through

Blocked when (the letter is the reason's code):
  A  the part isn't in process/checks/measures/index.csv, or its manifest or generator is missing
  B  a row's source or aspect isn't one of the words above (a typo must not pass)
  C  a fit row rests on a photo, a listing, an estimate or a guess, with no waiver; or a trusted row is hedged: a number
     followed by "?" in its value or evidence (2026-11-15: the 140 pack box passed on his "139 (140?)" logged as caliper)
  D  a real part has no answer for where its leads and plugs leave, what stands proud of it, which way round it goes, or its
     outline: nobody asked. (The pack box, 11-11: the model had no leads, so no number was wrong; the question was missing.)
  E  a real part has no photo row: nobody has looked at the real thing in this design
  F  "under test" on a real part's number (measure it instead), or with no prediction that covers it
  G  no predictions file for this print, or the newest one is already scored (write this print's before it starts)
  H  the part's check isn't in process/checks/registry.csv, or is broken, superseded, retired or only proposed
  I  an earlier print's question is unanswered: a predictions file (any part's, but this print's own) has a row with no
     result, "not reported", "open", or a bare "not tested" with no why. Every row needs a result or the reason it wasn't
     checked: "not printed: ...", "not assembled: ...", "not tested: ...", "carried into ...", or "waived by Zach: ...".
     Zach, 2026-11-15: "before we move on we answer questions about the print, or why it was not assembled/printed".
  J  an "under test" fit row on a print of LONG_PRINT hours or more (read off the G-code's name, `_11h45m`): test it on a small
     piece first, or Zach waives it. A rule carries what it was tested on (CLAUDE.md); the gate let two untested fits ride on long
     prints and both failed: the thick floor's nut pockets (3 h 57 m, 12-08) and the cover's sideways M3 taps (11 h 45 m, 12-11).

    python process/checks/print_gate.py --open            # every unanswered question, all prints (ask Zach these first)

The report also lists every untrusted number marked fit = no: those are the designer's own call that the fit doesn't hang on
them, and Zach can overrule any of them (process/checks/README.md, R10). Every run is appended to process/checks/gate_log.csv.
"""
import csv, datetime, glob, os, re, shutil, sys, tempfile

import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
import config
ROOT = config.REPO
CHECKS = os.path.relpath(config.CHECKS, ROOT)        # this folder, from the repo root: the control builds a copy of the tree
TRUSTED = {'caliper', 'his model', 'tested fit', 'his word'}
UNTRUSTED = {'photo', 'listing', 'estimate', 'guess'}
SOURCES = TRUSTED | UNTRUSTED | {'under test', 'drawn'}
ASKED = ('outline', 'exits', 'proud', 'orientation')          # of every real part
ASPECTS = set(ASKED) | {'photo', 'joint', 'fastener', 'other'}
LONG_PRINT = 2.0                                               # hours: rule J
BAD_STATUS = {'broken', 'superseded', 'retired', 'proposed'}
WHY = dict(outline='its outside sizes', exits='where its leads and plugs leave ("none" is an answer)', proud='what stands proud of it: caps, fins, labels, buttons ("none" is an answer)',
           orientation='which way round it goes in')


def rows(path):
    with open(path, encoding='utf-8', newline='') as f:
        return [{k: (v or '').strip() for k, v in r.items()} for r in csv.DictReader(f)]


def predictions(root, slug):
    """the newest predictions file for the part, and the prediction numbers in its table"""
    files = sorted(glob.glob(os.path.join(root, CHECKS, 'predictions', '*%s*.md' % slug)),   # by date, then written last: two on one day sort by name wrong (11-14)
                   key=lambda f: (os.path.basename(f)[:10], os.path.getmtime(f)))
    if not files:
        return None, set(), False
    text = open(files[-1], encoding='utf-8').read()
    return files[-1], set(re.findall(r'^\|\s*(\d+)\s*\|', text, re.M)), bool(re.search(r'^## Scored', text, re.M))


UNANSWERED = re.compile(r'not (yet )?reported|\*\*open\*\*|^\s*open|unknown|pending|tbd', re.I)
BARE = re.compile(r'^\W*not (tested|printed|assembled|reached)\W*$', re.I)   # a reason needs its why
HEDGED = re.compile(r'\d\s*\?')                                               # "139 (140?)": a reading he wasn't sure of


def _nums(cell):
    """'3' -> {3}; '2-4', '1 to 4', '6-8' -> the range"""
    m = re.match(r'^\s*(\d+)\s*(?:-|to|–)\s*(\d+)\s*$', cell)
    if m:
        return set(range(int(m.group(1)), int(m.group(2)) + 1))
    return {int(cell)} if cell.strip().isdigit() else set()


def loose_ends(root=ROOT, skip=None):
    """[(file, #, why)] for every prediction row in every file but skip (this print's own) without an answer"""
    out = []
    for f in sorted(glob.glob(os.path.join(root, CHECKS, 'predictions', '*.md'))):
        if skip and os.path.abspath(f) == os.path.abspath(skip):
            continue
        text = open(f, encoding='utf-8').read()
        head, _, scored = text.partition('\n## Scored')
        lines = [l for l in head.splitlines() if l.startswith('|')]
        hdr = [c.strip().lower() for c in lines[0].strip('|').split('|')] if lines else []
        asked = {}
        for l in lines:
            c = [x.strip() for x in l.strip('|').split('|')]
            if c and c[0].isdigit():
                asked[int(c[0])] = c[hdr.index('score')] if 'score' in hdr and hdr.index('score') < len(c) else None
        ans = {}
        for l in scored.splitlines():
            c = [x.strip() for x in l.strip('|').split('|')] if l.startswith('|') else []
            if len(c) >= 2:
                for n in _nums(c[0]):
                    ans[n] = ' | '.join(c[1:])
        for n in sorted(asked):
            a = ans.get(n, asked[n])
            if a is None or not a.strip():
                out.append((f, n, 'no result' if scored else 'never scored: if it printed, score it; if not, say why ("not printed: ...")'))
            elif UNANSWERED.search(a) or BARE.match(a):
                out.append((f, n, a[:70]))
    return out


def hours(gcode):
    """the print's length from the G-code's name (tools/orca.py writes `_3h57m` or `_33m`); None when the name doesn't say"""
    m = re.search(r'_(?:(\d+)h)?(\d+)m(?:_|\.|$)', os.path.basename(gcode or ''))
    return int(m.group(1) or 0) + int(m.group(2)) / 60 if m else None


def gate(part, root=ROOT, gcode=''):
    """(reasons that block, notes for Zach, rows). No reasons is a pass"""
    bad, notes = [], []
    index = os.path.join(root, CHECKS, 'measures', 'index.csv')
    entry = next((r for r in rows(index) if r['part'] == part), None) if os.path.exists(index) else None
    if not entry:
        return ['A  %s is not in process/checks/measures/index.csv' % part], notes, []
    manifest = os.path.join(root, CHECKS, 'measures', part + '.csv')
    if not os.path.exists(manifest):
        return ['A  no manifest: process/checks/measures/%s.csv' % part], notes, []
    if not os.path.exists(os.path.join(root, entry['generator'])):
        bad.append('A  generator missing: %s' % entry['generator'])
    R = rows(manifest)
    pfile, pnums, scored = predictions(root, entry['predictions'])
    if not pfile:
        bad.append('G  no predictions file: process/checks/predictions/*%s*.md' % entry['predictions'])
    elif scored:
        bad.append('G  the newest predictions (%s) are already scored: write this print\'s before it starts' % os.path.basename(pfile))
    for f, n, why in loose_ends(root, skip=pfile if pfile and not scored else None):
        bad.append('I  %s #%d is unanswered: %s' % (os.path.basename(f), n, why))
    reg = os.path.join(root, CHECKS, 'registry.csv')
    row = next((r for r in rows(reg) if r['id'] == entry['registry']), None) if os.path.exists(reg) else None
    if not row:
        bad.append('H  check %s is not in process/checks/registry.csv' % (entry['registry'] or '(none named)'))
    elif row['status'] in BAD_STATUS:
        bad.append('H  check %s is %s' % (entry['registry'], row['status']))
    for r in R:
        k, src, asp, fit, real, waived = r['key'], r['source'].lower(), r['aspect'].lower(), r['fit'].lower() == 'yes', r['real_part'], bool(r['waiver'])
        if src not in SOURCES or asp not in ASPECTS or r['fit'].lower() not in ('yes', 'no'):
            bad.append('B  %s: source "%s", aspect "%s", fit "%s" is not a word the gate knows' % (k, r['source'], r['aspect'], r['fit']))
            continue
        if src == 'under test':
            cited = set(re.findall(r'#(\d+)', r['evidence']))
            if real and not waived:
                bad.append('F  %s: a number about the real %s can be measured, not tested by a print' % (k, real))
            elif not (cited and cited <= pnums) and not waived:
                bad.append('F  %s: "under test" needs a prediction (#n) in this print\'s predictions file' % k)
            elif fit and not waived and (hours(gcode) or 0) >= LONG_PRINT:
                bad.append('J  %s: untested on a %.1f h print: test it on a small piece first, or Zach waives it' % (k, hours(gcode)))
        elif fit and src in TRUSTED and HEDGED.search(r['value'] + ' ' + r['evidence']):
            if waived:
                notes.append('waived by Zach: %s (%s, hedged): %s' % (k, r['value'], r['waiver']))
            else:
                bad.append('C  %s = %s is logged as %s but hedged (a number with "?"), so it is an estimate: %s' % (k, r['value'], src, r['evidence'] or 'no evidence given'))
        elif fit and src in UNTRUSTED:
            if waived:
                notes.append('waived by Zach: %s (%s, %s): %s' % (k, r['value'], src, r['waiver']))
            else:
                bad.append('C  %s = %s rests on %s: %s' % (k, r['value'], 'an ' + src if src == 'estimate' else 'a ' + src, r['evidence'] or 'no evidence given'))
        elif not fit and src in UNTRUSTED and asp != 'photo':
            notes.append('not measured, and the designer says the fit doesn\'t hang on it: %s = %s (%s). %s' % (k, r['value'], src, r['evidence']))
    for real in sorted({r['real_part'] for r in R if r['real_part']}):
        mine = [r for r in R if r['real_part'] == real]
        for a in ASKED:
            if not any(r['aspect'].lower() == a for r in mine):
                bad.append('D  the %s: nobody has asked %s' % (real, WHY[a]))
        ph = [r for r in mine if r['aspect'].lower() == 'photo']
        if not ph or not all(r['evidence'] or r['waiver'] for r in ph):
            bad.append('E  the %s: no photo of the real thing has been looked at for this design' % real)
    return bad, notes, R


def report(part, root=ROOT, gcode='', quiet=False):
    bad, notes, R = gate(part, root, gcode)
    if not quiet:
        print('print gate: %s  %s' % (part, 'BLOCKED' if bad else 'PASS'))
        for b in bad:
            print('  BLOCKED  ' + b)
        for n in notes:
            print('  note     ' + n)
        if R:
            n = len([r for r in R if r['source'].lower() in TRUSTED])
            print('  %d rows: %d measured or tested, %d under test, %d not measured, %d drawn' % (
                len(R), n, len([r for r in R if r['source'].lower() == 'under test']), len([r for r in R if r['source'].lower() in UNTRUSTED]), len([r for r in R if r['source'].lower() == 'drawn'])))
    if root == ROOT:
        log(part, 'BLOCKED' if bad else 'PASS', gcode, '; '.join(b.split('  ', 1)[0] + ' ' + b.split('  ', 1)[1][:60] for b in bad))
    return not bad


def log(part, verdict, gcode, why):
    p = os.path.join(ROOT, CHECKS, 'gate_log.csv')
    new = not os.path.exists(p)
    with open(p, 'a', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        if new:
            w.writerow(['when', 'part', 'verdict', 'gcode', 'why'])
        w.writerow([datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), part, verdict, gcode, why])


def sheet(part):
    """what to ask Zach: every blocked number, and every question nobody asked"""
    bad, _, _ = gate(part)
    ask = [b for b in bad if b[0] in 'CDEF']
    print('Measurement sheet for %s: %d to ask (the layout is in process/measure-sheets/, the steps in design-part 1.4)' % (part, len(ask)))
    for i, b in enumerate(ask):
        print('  %s. %s' % (chr(65 + i), b.split('  ', 1)[1]))
    other = [b for b in bad if b[0] not in 'CDEF']
    for b in other:
        print('  (not for the sheet) ' + b)


def control():
    """a clean part must pass; each planted fault must block with its own code"""
    tmp = tempfile.mkdtemp(prefix='gate_control_')
    H = 'key,real_part,aspect,value,source,fit,evidence,waiver\n'
    clean = H + ('len,widget,outline,40 x 20 x 10,caliper,yes,Zach 2026-01-01,\n' 'leads,widget,exits,none,his word,yes,Zach 2026-01-01,\n' 'cap,widget,proud,none,his word,yes,Zach 2026-01-01,\n'
                 'way,widget,orientation,label up,his word,yes,Zach 2026-01-01,\n' 'seen,widget,photo,top face,photo,no,2026-01-01: the top,\n' 'peg,,joint,4.6 in 5.1,tested fit,yes,ESC box,\n'
                 'squeeze,,joint,0.75,under test,yes,prediction #1,\n' 'wall,,other,2.0,drawn,no,,\n' 'bend,widget,other,10,estimate,no,his maybe; opens into free space,\n')

    old_ok = ('| # | Observable |\n|---|---|\n| 1 | fits |\n| 2 | holds |\n| 3 | rattles |\n\n## Scored 2026-01-01\n\n'
              '| # | Result |\n|---|---|\n| 1 | **pass** |\n| 2-3 | not printed: superseded by the widget |\n')

    def build(manifest=clean, pred='| # | Observable |\n|---|---|\n| 1 | holds |\n', status='legacy', index=True, gen=True, old=old_ok, gcode='widget_orca_PLA_45m.gcode'):
        shutil.rmtree(tmp, ignore_errors=True)
        os.makedirs(os.path.join(tmp, CHECKS, 'measures')); os.makedirs(os.path.join(tmp, CHECKS, 'predictions')); os.makedirs(os.path.join(tmp, 'twin'))
        if index:
            open(os.path.join(tmp, CHECKS, 'measures', 'index.csv'), 'w').write('part,generator,registry,predictions,note\nwidget,twin/widget.py,K99,widget,\n')
        if manifest is not None:
            open(os.path.join(tmp, CHECKS, 'measures', 'widget.csv'), 'w').write(manifest)
        if pred is not None:
            open(os.path.join(tmp, CHECKS, 'predictions', '2026-01-01-widget.md'), 'w').write(pred)
        if old is not None:
            open(os.path.join(tmp, CHECKS, 'predictions', '2025-12-01-gadget.md'), 'w').write(old)
        if gen:
            open(os.path.join(tmp, 'twin', 'widget.py'), 'w').write('')
        open(os.path.join(tmp, CHECKS, 'registry.csv'), 'w').write('id,status\nK99,%s\n' % status)
        return gate('widget', tmp, gcode)[0]

    ok = True
    b = build(); good = not b; ok &= good
    print('  %-66s %s' % ('the clean part passes', 'ok' if good else 'WRONG: %s' % b))
    b = build(clean.replace('squeeze,,joint,0.75,under test,yes,prediction #1,', 'squeeze,,joint,0.75,under test,yes,prediction #1,Zach 2026-01-02: "go"'), gcode='widget_orca_PLA_11h45m.gcode')
    good = not b; ok &= good
    print('  %-66s %s' % ('a waiver lets an untested fit onto a long print', 'ok' if good else 'WRONG: %s' % b))
    b = build(clean.replace('label up,his word,yes,Zach 2026-01-01,', 'label up,photo,yes,read off a photo,Zach 2026-01-02: "print it anyway"'))
    good = not b; ok &= good
    print('  %-66s %s' % ('a waiver in his words lets a photo row through', 'ok' if good else 'WRONG: %s' % b))
    plants = [('A', 'the part is not in the index', dict(index=False)), ('A', 'no manifest', dict(manifest=None)), ('A', 'the generator is gone', dict(gen=False)),
              ('B', 'a source misspelled ("calipr")', dict(manifest=clean.replace('caliper', 'calipr'))),
              ('C', 'a fit number picked by guess', dict(manifest=clean.replace('40 x 20 x 10,caliper', '40 x 20 x 10,guess'))),
              ('C', 'a fit fact read off a photo (which way round)', dict(manifest=clean.replace('label up,his word', 'label up,photo'))),
              ('C', 'a fit number from a listing', dict(manifest=clean.replace('40 x 20 x 10,caliper', '40 x 20 x 10,listing'))),
              ('C', 'his "maybe" on a number the fit hangs on', dict(manifest=clean.replace('10,estimate,no', '10,estimate,yes'))),
              ('C', 'a caliper reading with a "?" (his 139 (140?), 11-14)', dict(manifest=clean.replace('40 x 20 x 10,caliper,yes,Zach 2026-01-01,', '40 x 20 x 10,caliper,yes,Zach 2026-01-01: 40 (41?),'))),
              ('D', 'nobody asked where the leads leave (the 11-11 pack box)', dict(manifest=clean.replace('leads,widget,exits,none,his word,yes,Zach 2026-01-01,\n', ''))),
              ('D', 'nobody asked which way round it goes', dict(manifest=clean.replace('way,widget,orientation,label up,his word,yes,Zach 2026-01-01,\n', ''))),
              ('E', 'no photo of the real part', dict(manifest=clean.replace('seen,widget,photo,top face,photo,no,2026-01-01: the top,\n', ''))),
              ('F', '"under test" on the real part\'s size', dict(manifest=clean.replace('40 x 20 x 10,caliper', '40 x 20 x 10,under test'))),
              ('F', '"under test" with no prediction behind it', dict(manifest=clean.replace('prediction #1', 'prediction #7'))),
              ('J', 'an untested fit on an 11 h 45 m print (the cover\'s taps, 12-11)', dict(gcode='widget_orca_PLA_11h45m.gcode')),
              ('J', 'an untested fit on a 2 h 0 m print (the line itself)', dict(gcode='widget_orca_PLA_2h0m_song.gcode')),
              ('G', 'no predictions file', dict(pred=None)), ('G', 'predictions already scored', dict(pred='| 1 | holds |\n\n## Scored 2026-01-02\n')),
              ('I', 'an earlier print: a row "not reported"', dict(old=old_ok.replace('**pass**', 'not reported'))),
              ('I', 'an earlier print: a row left out of its score', dict(old=old_ok.replace('| 2-3 |', '| 2 |'))),
              ('I', 'an earlier print never scored', dict(old=old_ok.split('\n## Scored')[0])),
              ('I', 'a bare "not printed", no why', dict(old=old_ok.replace('not printed: superseded by the widget', 'not printed'))),
              ('I', 'an "open" result', dict(old=old_ok.replace('**pass**', '**open**: not known'))),
              ('H', 'the check is not registered', dict(status='legacy', index=True, manifest=clean, pred='| 1 | x |\n')), ('H', 'the check is broken', dict(status='broken'))]
    for code, what, kw in plants:
        if what == 'the check is not registered':
            build(); open(os.path.join(tmp, CHECKS, 'registry.csv'), 'w').write('id,status\nK01,legacy\n'); b = gate('widget', tmp)[0]
        else:
            b = build(**kw)
        good = any(x.startswith(code) for x in b); ok &= good
        print('  %-66s %s' % ('planted: ' + what, 'blocked (%s)' % code if good else 'NOT BLOCKED: THE GATE IS BROKEN %s' % b))
    shutil.rmtree(tmp, ignore_errors=True)
    print('control: %s' % ('every planted fault blocked' if ok else 'SOMETHING GOT THROUGH'))
    return ok


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--open' in a:
        L = loose_ends()
        for f, n, why in L:
            print('  %-40s #%-2d %s' % (os.path.basename(f), n, why))
        print('%d unanswered' % len(L))
        sys.exit(1 if L else 0)
    if '--control' in a:
        sys.exit(0 if control() else 1)
    if '--all' in a:
        parts = [r['part'] for r in rows(os.path.join(ROOT, CHECKS, 'measures', 'index.csv'))]
        sys.exit(0 if all([report(p) for p in parts]) else 1)
    if not a:
        sys.exit(__doc__)
    if '--sheet' in a:
        sheet(a[0]); sys.exit(0)
    gcode = a[a.index('--for') + 1] if '--for' in a else ''
    sys.exit(0 if report(a[0], gcode=gcode) else 1)
