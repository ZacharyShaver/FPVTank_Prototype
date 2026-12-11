"""Make a print hum a tune as it prints, like a musical road: re-time the sparse infill so the motors sing notes.

    python tools/print_song.py builds/head-v2/out/gcode/part.gcode            # writes part_song.gcode + part_song.wav
    python tools/print_song.py part.gcode --layer 5 --every 20 --tempo 160    # start on layer 5, replay every 20 layers

A stepper hums at its step rate. On the K2 Pro (CoreXY, 200 steps a turn, 40 mm a turn) each motor makes 5 full steps
per mm of belt, so a belt speed of f/5 mm/s hums at f Hz. Motor A's belt moves at vx+vy and motor B's at vx-vy. Grid
infill runs at 45 deg, so one motor turns alone and the hum is a single clean note.

Only the feedrate changes: the same lines, the same extrusion per mm, cut at note boundaries. Only sparse infill sings
(its lines, and the short arcs joining them); walls, skins and travel keep their speeds, so the tune waits while they
print and picks up on the next infill line. Notes are capped by the flow limit (filament_max_volumetric_speed): a note
too fast for a line drops an octave there.

The .wav renders the predicted hum, so the tune can be heard before printing. The absolute pitch is a model
(full-step rate); the real hum may sit an octave off, and --octave moves the whole song.
"""
import argparse, math, os, re, struct, sys, wave

STEPS_PER_MM = 200 / 40            # full steps per mm of belt (stepper_x/y: 200 full steps, rotation_distance 40)
FIL_AREA = math.pi * 0.875 ** 2    # 1.75 mm filament
NAMES = {'C': -9, 'D': -7, 'E': -5, 'F': -4, 'G': -2, 'A': 0, 'B': 2}

# Ode to Joy (Beethoven, public domain): note + octave, then beats.
SONGS = {
    'ode': 'E5 1 E5 1 F5 1 G5 1  G5 1 F5 1 E5 1 D5 1  C5 1 C5 1 D5 1 E5 1  E5 1.5 D5 .5 D5 2 '
           'E5 1 E5 1 F5 1 G5 1  G5 1 F5 1 E5 1 D5 1  C5 1 C5 1 D5 1 E5 1  D5 1.5 C5 .5 C5 2',
    'scale': 'C5 1 D5 1 E5 1 F5 1 G5 1 A5 1 B5 1 C6 2',
}


def freq(note, octave_shift=0):
    name, acc, octv = re.fullmatch(r'([A-G])([#b]?)(\d)', note).groups()
    semis = NAMES[name] + {'#': 1, 'b': -1, '': 0}[acc] + 12 * (int(octv) - 4 + octave_shift)
    return 440.0 * 2 ** (semis / 12)


def parse_song(text, tempo, octave_shift):
    tok = text.split()
    beat = 60.0 / tempo
    notes = [(freq(tok[i], octave_shift), float(tok[i + 1]) * beat) for i in range(0, len(tok), 2)]
    # Repeated pitches would blur into one long note: end the first with a short dip an octave down.
    out = []
    for i, (f, d) in enumerate(notes):
        if i + 1 < len(notes) and notes[i + 1][0] == f:
            out += [(f, d - 0.05), (f / 2, 0.05)]
        else:
            out.append((f, d))
    return out


def words(line):
    code = line.split(';', 1)[0].split()
    cmd = code[0].upper() if code else ''
    if cmd not in ('G0', 'G1', 'G2', 'G3'):     # macros (EXCLUDE_OBJECT_START NAME=...) carry no numbers
        return cmd, {}
    return cmd, {w[0].upper(): float(w[1:]) for w in code[1:] if len(w) > 1}


def path_len(cmd, x, y, nx, ny, w):
    """Path length of a move; for G2/G3, the arc round its centre (I, J from the start)."""
    if cmd in ('G2', 'G3') and ('I' in w or 'J' in w):
        cx, cy = x + w.get('I', 0.0), y + w.get('J', 0.0)
        r = math.hypot(x - cx, y - cy)
        a0, a1 = math.atan2(y - cy, x - cx), math.atan2(ny - cy, nx - cx)
        sweep = ((a0 - a1) if cmd == 'G2' else (a1 - a0)) % (2 * math.pi)
        return r * (sweep or 2 * math.pi)
    return math.hypot(nx - x, ny - y)


def fmt(v, nd):
    s = f'{v:.{nd}f}'.rstrip('0').rstrip('.')
    return s if s not in ('-0', '') else '0'


def run(src, dst, song, layer0, every, vol_max, vmin=15.0, pause=True):
    lines = open(src, encoding='utf-8', errors='replace').read().splitlines()
    if not any(l.strip().startswith('M83') for l in lines[:400]):
        sys.exit('needs relative extrusion (M83); this file has none near the top')
    out, log = [], []                       # log: (seconds, motor A Hz, motor B Hz) per sung move; ('gap', seconds)
    x = y = 0.0
    f_orig = f_emit = 3000.0                # mm/min: the file's feedrate in effect, and the one last written
    absolute = True
    layer, typ = -1, ''
    ni, t_left = None, 0.0                  # current note index and time left in it; None = not playing
    octave_drops = 0

    def advance(spent):
        nonlocal ni, t_left
        t_left -= spent
        while ni is not None and t_left <= 1e-6:
            ni += 1
            if ni >= len(song):
                ni, t_left = None, 0.0
            else:
                t_left += song[ni][1]

    for line in lines:
        s = line.strip()
        if s.startswith(';LAYER_CHANGE'):
            layer += 1
            if (layer >= layer0 and (layer - layer0) % every == 0) if every else layer == layer0:
                ni, t_left = 0, song[0][1]
                if pause:                   # stop before the first play, so he can be at the printer (12-11: he missed it)
                    out.append('PAUSE ; the song is next: come to the printer, then resume')
                    pause = False
        elif s.startswith(';TYPE:'):
            typ = s[6:]
        cmd, w = words(s)
        if cmd == 'G90':
            absolute = True
        elif cmd == 'G91':
            absolute = False
        if cmd not in ('G0', 'G1', 'G2', 'G3'):
            out.append(line)
            continue
        nx = (w['X'] if absolute else x + w['X']) if 'X' in w else x
        ny = (w['Y'] if absolute else y + w['Y']) if 'Y' in w else y
        if 'F' in w:
            f_orig = w['F']
        L = path_len(cmd, x, y, nx, ny, w)
        e = w.get('E', 0.0)
        infill = ni is not None and typ == 'Sparse infill' and absolute and e > 0 and L > 0.5

        if infill and cmd in ('G2', 'G3') and set(w) <= {'X', 'Y', 'I', 'J', 'E', 'F'}:
            # The short arcs joining grid lines hold the current note's speed (an arc's motors glide, so it's a
            # slur, not a clean note); left fast, each one is a chirp that chops the tune.
            fq = song[ni][0]
            v = fq / STEPS_PER_MM / 1.2
            while v > vol_max / (e / L * FIL_AREA):
                v /= 2; fq /= 2
            body = re.sub(r'\s*F[\d.]+', '', s.split(';')[0]).strip()
            out.append(f'{body} F{fmt(v * 60, 1)} ; note {fq:.0f} Hz (arc)')
            f_emit = v * 60
            log.append((L / v, fq, fq * 0.4))
            advance(L / v)
            x, y = nx, ny
            continue

        if not (infill and cmd == 'G1' and set(w) <= {'X', 'Y', 'E', 'F'}):
            if ni is not None and f_orig > 0:     # the song waits: count the time for the preview
                t = L / (f_orig / 60)
                if log and log[-1][0] == 'gap':
                    log[-1] = ('gap', log[-1][1] + t)
                else:
                    log.append(('gap', t))
            if 'F' not in w and f_emit != f_orig:
                out.append(f'G1 F{fmt(f_orig, 3)}')
            f_emit = f_orig
            out.append(line)
            x, y = nx, ny
            continue

        ux, uy = (nx - x) / L, (ny - y) / L
        k = max(abs(ux + uy), abs(ux - uy))         # the faster motor's belt mm per mm of travel
        v_cap = vol_max / (e / L * FIL_AREA)        # mm/s the flow limit allows on this line
        done, e_done = 0.0, 0.0
        while done < L - 1e-6 and ni is not None:
            fq = song[ni][0]
            v = fq / STEPS_PER_MM / k
            while v > v_cap:
                v /= 2; fq /= 2; octave_drops += 1
            while v < vmin:
                v *= 2; fq *= 2
            seg = min(L - done, v * t_left)
            last = done + seg >= L - 1e-6
            done += seg
            px, py = (nx, ny) if last else (x + ux * done, y + uy * done)
            pe = round(e - e_done, 5) if last else round(e * seg / L, 5)
            e_done += pe
            out.append(f'G1 X{fmt(px, 3)} Y{fmt(py, 3)} E{fmt(pe, 5)} F{fmt(v * 60, 1)} ; note {fq:.0f} Hz')
            f_emit = v * 60
            vx, vy = ux * v, uy * v
            log.append((seg / v, abs(vx + vy) * STEPS_PER_MM, abs(vx - vy) * STEPS_PER_MM))
            advance(seg / v)
        if done < L - 1e-6:                          # the song ended mid-line: finish it at its own speed
            out.append(f'G1 X{fmt(nx, 3)} Y{fmt(ny, 3)} E{fmt(round(e - e_done, 5), 5)} F{fmt(f_orig, 3)}')
            f_emit = f_orig
        x, y = nx, ny

    with open(dst, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(out) + '\n')
    return log, octave_drops


def render(log, path, rate=22050):
    """The predicted hum: each motor a buzzy tone at its full-step rate; quiet where the song waits (cut to 1 s)."""
    samples, phA, phB = [], 0.0, 0.0
    for item in log:
        if item[0] == 'gap':
            samples += [0.0] * int(min(item[1], 1.0) * rate)
            continue
        dur, fa, fb = item
        n = int(dur * rate)
        for i in range(n):
            phA += fa / rate; phB += fb / rate
            amp = min(1.0, i / 80, (n - i) / 80)
            sa = sum(math.sin(2 * math.pi * h * phA) / h for h in (1, 2, 3)) if fa > 20 else 0.0
            sb = sum(math.sin(2 * math.pi * h * phB) / h for h in (1, 2, 3)) if fb > 20 else 0.0
            samples.append(0.25 * amp * (sa + sb))
    with wave.open(path, 'wb') as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(rate)
        wv.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, s)) * 32000)) for s in samples))
    return len(samples) / rate


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('gcode')
    ap.add_argument('--song', default='ode', help=f"one of {', '.join(SONGS)}, or notes as 'C5 1 E5 1 G5 2'")
    ap.add_argument('--tempo', type=float, default=150, help='beats a minute')
    ap.add_argument('--octave', type=int, default=0, help='move the whole song up or down by octaves')
    ap.add_argument('--layer', type=int, default=3, help='first layer it plays on (0 = the first layer)')
    ap.add_argument('--every', type=int, default=0, help='start it again every N layers (0 = play once)')
    ap.add_argument('--flow', type=float, default=12.0, help='mm3/s cap (his PLA filament_max_volumetric_speed)')
    ap.add_argument('--no-pause', action='store_true', help='play without stopping first (default: PAUSE before the first play)')
    a = ap.parse_args()
    song = parse_song(SONGS.get(a.song, a.song), a.tempo, a.octave)
    base = os.path.splitext(a.gcode)[0]
    log, drops = run(a.gcode, base + '_song.gcode', song, a.layer, a.every, a.flow, pause=not a.no_pause)
    played = sum(it[0] for it in log if it[0] != 'gap')
    waits = sum(1 for it in log if it[0] == 'gap' and it[1] > 0.3)
    secs = render(log, base + '_song.wav') if log else 0
    print(f'{base}_song.gcode: {played:.1f} s of notes ({sum(d for _, d in song):.1f} s in the song), '
          f'{waits} waits over 0.3 s for walls/skins, {drops} notes dropped an octave for flow')
    print(f'{base}_song.wav: {secs:.1f} s preview')
