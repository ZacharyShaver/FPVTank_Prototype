"""The vented box's page from pack_vent_run.py's results: python builds/twin/pack_vent_page.py -> out/pack_vent_view.html"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pack_vent as V
OUT = os.path.dirname(V.JSON)
J = lambda n: json.load(open(os.path.join(OUT, n))) if os.path.exists(os.path.join(OUT, n)) else None
summ, ctl, h6, sol, R = J('pack_vent_fields.json'), J('pack_vent_control.json'), J('pack_vent_h06.json'), J('pack_vent_solver.json'), J('pack_vent.json')
des = {d['name']: d for d in R['designs']}
src = {'solid': 'solid', '75 %': 'least-loaded 75 %', 'all windows': 'all windows'}
weak = lambda n: min(v['g'] for v in summ[n].values())
worst_case = min(summ['75 %'], key=lambda k: summ['75 %'][k]['g'])
rows = []
for n in summ:
    d = des.get(src.get(n, ''), None)
    rows.append(dict(name=n, open='%.0f %%' % (100 * d['area'] / R['wall_area']) if d else 'slit', grams=('%.0f g' % d['box_g']) if d else '-'))
verdict = ('<b>The 75 %% vented box holds nearly as well as the solid one: %.0f g against %.0f g at its weakest.</b> Both crack first at %s, '
           'which the windows don\'t touch. Open every window and it drops to %.0f g, cracking in the windows on a side hit.') % (
    weak('75 %'), weak('solid'), summ['solid'][min(summ['solid'], key=lambda k: summ['solid'][k]['g'])]['where'], weak('all windows'))
spread = 'Grid spread: not run.'
if not h6 and os.path.exists(os.path.join(OUT, 'superseded - pack_vent_h06 (wall load missed the face).json')):
    spread = ("Grid spread: rerunning. The first try on finer cubes (0.6 mm) put the pack's push on 76 stray points on one wall "
              "instead of the wall's face, and read the mirror-symmetric solid box as 14 g on one side and 35 g on the other. "
              "Fixed (the push now finds the wall's real face; the same points as before at 0.75 mm, so the numbers above stand); "
              "the repeat runs on the CPU and must read the solid box's two sides equal before it counts.")
if h6:
    parts = []
    for n in [k for k in h6 if isinstance(h6[k], dict)]:
        a, b = weak(n), min(v['g'] for v in h6[n].values())
        parts.append('%s %.0f g at 0.75 mm, %.0f g at 0.6 mm (%+.0f %%)' % (n, a, b, 100 * (b / a - 1)))
    spread = 'Grid spread (the same solve on finer cubes): ' + '; '.join(parts) + '. Peaks at sharp corners grow as the cubes shrink, so read the ranking, not the exact g.'
    if not h6.get('symmetry_ok', False):
        spread += " <b>But the solid box's two side hits disagree on the finer grid, so this spread is not trusted.</b>"
c = 'Slit control: not run.'
if ctl:
    a, b = 'kicked from -y', 'kicked from +y'
    c = ('Slit control (a 1 mm cut along one long wall of the solid box): with the pack on the slit wall %.0f → %.0f g (%s); on the other wall %.0f → %.0f g (%s). %s') % (
        summ['solid'][a]['g'], summ['slit control'][a]['g'], 'weaker, as it should be' if ctl['weaker'] else 'NOT weaker',
        summ['solid'][b]['g'], summ['slit control'][b]['g'], 'the same, as it should be' if ctl['same'] else 'CHANGED',
        'PASS: the sim finds a weak wall where it is.' if ctl['weaker'] and ctl['same'] else 'FAIL.')
if sol:
    c += ' Solver: %s on the CPU, checked against the morning\'s GPU run (worst case off by %.2f %%).' % ('pyamg' if sol['solver'] == 'amg' else 'the old multigrid', 100 * sol['parity_worst'])
limits = ['<b>Nothing touches the box but its mounts.</b> In the robot the box sits inside the body, so a drop or a kick reaches it only '
          'through the floor piece\'s screws and pegs, as here. A bench drop or kick where the ground meets the box is a different load '
          '(Zach, 2026-11-21): it is worth something only where it breaks the box where this predicts.',
          '<b>The floor piece is taken as rigid.</b> Testing the floor plate itself, with the force put into the plate, is a separate test.',
          'One stiffness and one crack stress (25 MPa) for all directions. Printed PLA is weaker across its layers, and the long walls\' layers run horizontally, so a side hit is likely worse than shown.',
          'The pack is a 300 g weight spread on one face. Its real weight, and how it sits, are guesses.',
          'A g number is a ranking more than a promise: a knee-height fall onto concrete, stopped over a few mm, is very roughly tens of g.',
          'Heat is not simulated. The windows open 31 % of the long walls; whether that cools the pack is for the bench.']
guesses = [['Pack weight', '300 g', 'guess', 'every g number, in proportion'],
           ['PLA crack stress', '25 MPa', 'rule of thumb, not tested', 'every g number, in proportion'],
           ['Nut pull-in force', '%.0f N' % V.NUT_N, 'estimate in pack_through', 'the nut column only'],
           ['Window size and pitch', '7 mm diamonds, 10 mm pitch', 'picked', 'strut width 2.1; the 45° edges are what make them support-free'],
           ['Windows stop short of posts / floor / rim', '2.5 / 2.5 / 3 mm', 'picked', 'where the struts sit']]
bench = ('Screw the solid tall box and the vented box to floor pieces on a heavy board, the pack in each. The closest match to the robot: '
         'drop or knock the board so the board takes the hit and nothing meets the box. Same way for both, harder each round; note which '
         'cracks first and where. Prediction: both crack first at the end wall by the lead slot, at about the same drop; the vented box\'s '
         'windows don\'t crack first. A drop or kick where the ground hits the box itself is a different load from the robot\'s: it counts '
         'only if the break lands where predicted. Then a pack run warm in each, for heat.')
meta = dict(verdict=verdict, rows=rows, worst_case=worst_case, spread=spread, control=c, limits=limits, guesses=guesses, bench=bench)
print(V.view(meta))
