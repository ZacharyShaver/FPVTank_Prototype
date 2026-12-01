"""The K2's print history into process/timeline/prints.csv, for the timeline (Zach, 2026-11-14: "Prints and the results would be nice on the timeline").

    python tools/print_history.py     # reads the printer's job list (read-only), merges it into prints.csv, keeps every result written there

Moonraker's /server/history/list gives each job's file, start, status, print time and filament. The result column is ours: write what
the bench showed (from the scored predictions, the ledger or his words). A refresh never overwrites it. Prints that aren't the robot's
(his own models) are left out: only KEEP's names count.
"""
import csv, datetime, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import k2
import timeline

OUT = os.path.join(timeline.T, 'prints.csv')
COLS = ['date', 'time', 'file', 'status', 'minutes', 'grams', 'area', 'result']
KEEP = r'_orca_|^ball_|^cradle|^base_|^BODY_NUMBA|^stitch|^stub|^PCA9685_Simple_Case'   # sliced here (tools/orca.py), or the head's September parts
SKIP = r'phone_mount'                                                                  # sliced here, but not the robot's
AREA = [('Brain box', r'pack|rest\d|spring|peg|walled_bay|screw_plate|screw_pad|strap|stack_test|pi_box|PCA9685'),
        ('Sim and gauges', r'tumble|E4_|spacers|drop_stand|minis'),
        ('Body', r'trainer|nose_'),
        ('Mule', r'mule|torque_arm|pi_shelf'),
        ('Head', r'.')]
G_PER_MM = 2.98e-3            # 1.75 mm PLA at 1.24 g/cm3; TPU within a few %

# first results, from the memory notes, the ledger and the scored predictions (2026-11-14). Matched on the file name, the first hit wins
SEED = [('screw_pad_test_orca_PLA_26m', 'Supports off: the pad rings over the three hollow-peg holes drooped into strands (L28). Threads and pegs not yet reported.'),
        ('pack_rig_grip_orca_PLA_1h24m', ''),
        ('pack_parts_grip_orca_PLA_1h23m', ''),
        ('pack_parts_grip_orca_PLA_1h22m', 'Corner slots: the pack and both leads fit. About 3 mm of play along the length: the box was drawn from the model\'s 141, never calipered (L25). Redrawn at 140.'),
        ('pack_all', 'Corners lifted (L24). Rerun after a wash held flat to 10 %, then cancelled for the corner-slot design.'),
        ('screw_plate', 'Read by Zach: M3 threads by hand into 3.1, passes 3.5 (vertical holes, PLA).'),
        ('walled_bay', 'A square corner of the 2.6 floor patch broke in the drops; later floors get rounded corners.'),
        ('spring_clips', 'TPU clips, for the spring stack.'),
        ('spring_plate', 'PLA parts fit with no force, 0.1-0.3 mm of wiggle; both ESCs go in both boxes.'),
        ('rest', 'The box prints: friction pegs and 0.3 pad gaps sit inside print noise. His call: the lid holds.'),
        ('stack_test', 'The box prints: friction pegs and 0.3 pad gaps sit inside print noise.'),
        ('peg_test', 'A 5 mm peg wants a 5.1 hole: slightly tight, a little snap. 5.3 and up fall out when tipped.'),
        ('trainer_tub', 'All fits loose, nothing held, the back empty, the tub too long.'),
        ('minis', 'The mini T3 and the low winner.'),
        ('E4_weeble', 'Drops stopped halfway, all upright: settled, not scored.'),
        ('claude_pla_bearing', 'Print-in-place bearing spins at a 0.5 mm gap.'),
        ('pan_set9', 'The horn in a pocket at 0.10 a side held; the 688 on the barrel smooth; the gear fits.'),
        ('pan_set8', 'Wires threaded end to end. On the bench the pan gear slipped and dragged: redesigned as set 9.'),
        ('pan_set7', 'The drop-in shelf ring printed support-free. The stub snapped on tightening: set 8.'),
        ('pan_set6', 'Coned drum bore with no supports; the spline-in input gear. Post v3 fits.'),
        ('spares_pins_tabblock', 'Small parts came loose without a raft; reprinted with one.'),
        ('cradle.stl', 'Round 1 cradle: the wires thread well.')]


def fetch():
    r = k2.api('GET', '/server/history/list?limit=1000&order=asc')
    return r.get('result', r)['jobs']


def main():
    old = {(r['date'], r['time'], r['file']): r for r in timeline.rows(OUT)} if os.path.exists(OUT) else {}
    out = []
    for j in fetch():
        f = j['filename']
        if not re.search(KEEP, f) or re.search(SKIP, f, re.I) or j['status'] == 'in_progress':
            continue
        t = datetime.datetime.fromtimestamp(j['start_time'])
        d, hm = t.strftime('%Y-%m-%d'), t.strftime('%H:%M')
        r = old.get((d, hm, f)) or {}
        res = r.get('result') or next((x for k, x in SEED if k in f), '')
        out.append(dict(date=d, time=hm, file=f, status=j['status'], minutes=round(j.get('print_duration', 0) / 60),
                        grams=round(j.get('filament_used', 0) * G_PER_MM), area=r.get('area') or next(n for n, pat in AREA if re.search(pat, f)), result=res))
    with open(OUT, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, COLS); w.writeheader(); w.writerows(out)
    print('wrote %s: %d prints, %d with a result' % (OUT, len(out), sum(1 for r in out if r['result'])))


if __name__ == '__main__':
    main()
