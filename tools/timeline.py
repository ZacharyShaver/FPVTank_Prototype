"""The project's timeline page: every graphic one click away, with the decisions, workflow changes and findings in date order.

    python tools/timeline.py      # writes process/timeline/out/timeline.html (the "Scorpion Timeline" artifact)

Zach, 2026-11-14: "a clean way for me to navigate all these graphics ... a development timeline that someone can look back on over
this project, built for both people and yourself in the future".

Sources, all in the repo:
  process/timeline/graphics.csv    one row per published page: date, title, url, area, kind, what. Add a row when a page is published
  process/timeline/workflow.csv    one row per change to how the work is done: date, change, why, where
  process/decisions.md             every "## date: title" entry, with its text
  research/data/iterations.csv, iterations_live.csv    the findings (P and L rows)
  process/timeline/prints.csv      every print of the robot's, from the K2's history (python tools/print_history.py), with its result
Republish with the Artifact tool and the url in process/timeline/README.md, so the link stays the same.
"""
import csv, html, json, os, re, sys
import config
ROOT = config.REPO
T = config.TIMELINE
AREAS = (('Mule', r'\bmule|torque arm'),
         ('Brain box', r"brain box|pack|esc\b|pi box|pi's box|holder|peg|screw|stack|bay|floor|tub|twin|clip|battery|box prints"),
         ('Sim and gauges', r'gauge|search|sampled|scorecard|knob|tumble|unibody|capability|mujoco|surrogate|drop'),
         ('Body', r'bodies|chassis|hull|wheels|trainer|fender|drivetrain|drive motor'),
         ('Head', r'head|pan|cradle|ball|camera|servo|ribbon|drum|gear|hub|shelf|snap|pin|seam|post|horn|tilt|coil|tree|base'),
         ('Body', r'body|leg|tail|rugged|arm|nose|mule|stand'),
         ('Process', r'.'))


def rows(path):
    with open(path, encoding='utf-8', errors='replace', newline='') as f:
        return [{k: (v or '').strip() for k, v in r.items()} for r in csv.DictReader(f)]


def area_of(text, date=''):
    """by keyword, in the order above. The brain box work started 2026-11-03, so nothing earlier is filed under it"""
    t = text.lower()
    for name, pat in AREAS:
        if name == 'Brain box' and date and date < '2026-11-03':
            continue
        if re.search(pat, t):
            return name
    return 'Process'


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'~~(.+?)~~', r'<s>\1</s>', s)
    return re.sub(r'`([^`]+)`', r'<code>\1</code>', s)


def render(md):
    """enough markdown for decisions.md: paragraphs, one level of bullets with continuation lines, tables kept as they are"""
    out, para, items = [], [], []

    def flush():
        nonlocal para, items
        if para:
            out.append('<p>' + inline(' '.join(para)) + '</p>'); para = []
        if items:
            out.append('<ul>' + ''.join('<li>' + inline(' '.join(i)) + '</li>' for i in items) + '</ul>'); items = []
    table = []
    for line in md.splitlines() + ['']:
        if line.lstrip().startswith('|'):
            if para or items:
                flush()
            table.append(line.strip()); continue
        if table:
            body = [r for r in table if not re.match(r'^\|[\s:|-]+\|$', r)]
            out.append('<div class="tw"><table>' + ''.join('<tr>' + ''.join('<td>' + inline(c.strip()) + '</td>' for c in r.strip('|').split('|')) + '</tr>' for r in body) + '</table></div>')
            table = []
        if not line.strip():
            flush()
        elif re.match(r'^\s*([-*]|\d+\.)\s+', line):
            if para:
                flush()
            items.append([re.sub(r'^\s*([-*]|\d+\.)\s+', '', line)])
        elif items and line.startswith(' '):
            items[-1].append(line.strip())
        else:
            if items:
                flush()
            para.append(line.strip())
    flush()
    return ''.join(out)


def decisions():
    text = open(config.DECISIONS, encoding='utf-8').read()
    out = []
    for m in re.finditer(r'^## (\d{4}-\d{2}-\d{2})([^:\n]*): (.+)\n([\s\S]*?)(?=^## |\Z)', text, re.M):
        date, when, title, body = m.group(1), m.group(2).strip(' ()'), m.group(3).strip(), m.group(4).strip()
        old = 'superseded' in title.lower()
        title = re.sub(r'\s*\(\*\*superseded\*\*.*?\)\s*$', '', title)
        first = re.sub(r'\s+', ' ', re.sub(r'[*`~]', '', body.split('\n\n')[0]))
        out.append(dict(kind='decision', date=date, when=when, title=title, area=area_of(title, date), what=first[:220] + ('...' if len(first) > 220 else ''), body=render(body), old=old))
    return out


def findings():
    out = []
    for f in ('iterations.csv', 'iterations_live.csv'):
        for r in rows(os.path.join(config.RESEARCH, 'data', f)):
            d = (r.get('found_at') or '')[:10]
            if not re.match(r'\d{4}-\d{2}-\d{2}', d):
                continue
            out.append(dict(kind='finding', date=d, title='%s: %s' % (r['id'], r.get('subsystem', '')), area=area_of(r.get('subsystem', ''), d),
                            what=r.get('finding', ''), fix=r.get('fix', ''), tag=r.get('category', ''), by=r.get('found_by', '')))
    return out


def name_of(f):
    """pack_rig_grip_orca_PLA_1h24m.gcode -> pack rig grip"""
    n = re.sub(r'(_orca)?_(PLA|PETG|TPU|ASA)_.*$', '', f)
    return re.sub(r'\.stl$', '', n).replace('_', ' ').strip()


def prints():
    p = os.path.join(T, 'prints.csv')
    if not os.path.exists(p):
        return []
    S = dict(completed='printed', cancelled='cancelled')
    return [dict(kind='print', date=r['date'], title=name_of(r['file']), area=r['area'], tag=S.get(r['status'], r['status']), file=r['file'], time=r['time'],
                 what='%s at %s, %s min, %s g' % (S.get(r['status'], r['status']).capitalize(), r['time'], r['minutes'], r['grams']), result=r['result'])
            for r in rows(p)]


def robots():
    """the robots so far, oldest first, as photos at the top of the page (Zach, 2026-12-11): photos.csv, pictures in photos/"""
    import base64, html
    f = os.path.join(T, 'photos.csv')
    if not os.path.exists(f):
        return ''
    out = []
    for r in sorted(rows(f), key=lambda r: int(r['order'])):
        b = base64.b64encode(open(os.path.join(T, 'photos', r['file']), 'rb').read()).decode()
        out.append('<figure><img alt="%s" src="data:image/jpeg;base64,%s"><figcaption><b>%s</b>%s</figcaption></figure>' % (
            html.escape(r['title']), b, html.escape(r['title']), html.escape(r['what'])))
    return '<details class="rob"><summary>The robots so far (%d)</summary><section class="robots">%s</section></details>' % (len(out), ''.join(out))   # closed by default (Zach: it took a whole page)


def build():
    G = [dict(kind='graphic', date=r['date'], title=r['title'], url=r['url'], area=r['area'], tag=r['kind'], what=r['what']) for r in rows(os.path.join(T, 'graphics.csv'))]
    W = [dict(kind='workflow', date=r['date'], title=r['change'], area='Process', what=r['why'], where=r['where']) for r in rows(os.path.join(T, 'workflow.csv'))]
    E = G + W + decisions() + findings() + prints()
    order = dict(workflow=0, decision=1, finding=2, graphic=3, print=4)
    E.sort(key=lambda e: (e['date'], -order[e['kind']], e.get('time', '')), reverse=True)
    page = open(os.path.join(T, 'template.html'), encoding='utf-8').read().replace('/*DATA*/', 'window.ENTRIES=' + json.dumps(E).replace('</', '<\\/') + ';')
    page = page.replace('<!--ROBOTS-->', robots())
    os.makedirs(os.path.join(T, 'out'), exist_ok=True)
    p = os.path.join(T, 'out', 'timeline.html')
    open(p, 'w', encoding='utf-8').write(page)
    n = lambda k: len([e for e in E if e['kind'] == k])
    print('wrote %s (%.0f KB): %d graphics, %d decisions, %d workflow changes, %d findings, %d prints, %s to %s' % (p, len(page) / 1e3, n('graphic'), n('decision'), n('workflow'), n('finding'), n('print'), E[-1]['date'], E[0]['date']))
    bad = [g['title'] for g in G if not re.match(r'https://claude\.ai/artifact/\w+$', g['url'])]
    if bad:
        print('BAD urls:', bad); return False
    return True


if __name__ == '__main__':
    sys.exit(0 if build() else 1)
