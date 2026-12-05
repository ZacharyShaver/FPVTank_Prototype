"""The mule's wiring, every wire: one schematic, the ESP32's and the Pi's pin headers, and the wire list.

Writes builds/twin/out/mule_wiring/:
    mule_wiring.html      the page (published as the artifact "Mule Wiring")
    mule_wiring.png       the schematic alone, for his phone
    mule_pins.png         the two pin headers, for his phone

Sources, newest first (process/decisions.md unless named):
    2026-12-01  bench: ESC plugs cut, 2 mm bullets for the mule; encoder FR on 23/22; ESC lead on ch 1 for the right side;
                the right side's drive flag flips (no rewire); both stops tested
    2026-11-30  week plan (process/plans/2026-11-30-mule-week.html): Saturday's assembly and first power; FL 32/33, RR 18/19, RL 25/26
    2026-11-27  the Mini560 Pro feeds pins 2/4 and 6/14; the ESP32 runs off the Pi's USB
    2026-11-08  one pack for the motors (Y-harness), one for the Pi; stop button on the OE gate, GPIO 27 reads it;
                IMU on its own serial wire; INA219 at 0x41 off the PCA's far header
    FPVTank_Control HARDWARE.md: the Pi -> PCA9685 wires (verified wire by wire, July), OE pull-up, ch 0 left / ch 1 right

Run:  python builds/twin/mule_wiring.py          (writes the page and renders both PNGs with headless Edge)
"""
import html, os, subprocess, sys
import pathlib; sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents if (p / 'tools' / 'config.py').is_file()) / 'tools'))
import config

OUT = os.path.join(config.TWIN_OUT, 'mule_wiring')
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'

# ---------------------------------------------------------------- drawing helpers

def esc(s):
    return html.escape(s, quote=True)


class Svg:
    def __init__(self):
        self.boxes, self.wires, self.top, self.text = [], [], [], []

    def box(self, x, y, w, h, later=False, cls='box'):
        self.boxes.append(f'<rect class="{cls}{" later" if later else ""}" x="{x}" y="{y}" width="{w}" height="{h}" rx="6"/>')

    def wire(self, pts, kind, later=False, layer=None):
        p = ' '.join(f'{x},{y}' for x, y in pts)
        tgt = self.wires if layer is None else layer
        tgt.append(f'<polyline class="halo" points="{p}"/>')
        tgt.append(f'<polyline class="w w-{kind}{" later" if later else ""}" points="{p}"/>')

    def dot(self, x, y, kind):
        self.top.append(f'<circle class="dot d-{kind}" cx="{x}" cy="{y}" r="4.2"/>')

    def resistor(self, x0, y, kind, later=False, n=4, w=34, h=7):
        """A zigzag resistor on a horizontal wire from x0 to x0 + w (draws its own halo gap)."""
        step = w / (2 * n)
        pts = [(x0, y)] + [(x0 + step * (2 * i + 1), y + (-h if i % 2 == 0 else h)) for i in range(n)] + [(x0 + w, y)]
        p = ' '.join(f'{x:.1f},{yy:.1f}' for x, yy in pts)
        self.top.append(f'<rect class="gap" x="{x0 - 1}" y="{y - h - 3}" width="{w + 2}" height="{2 * h + 6}"/>')
        self.top.append(f'<polyline class="w w-{kind}{" later" if later else ""}" points="{p}"/>')

    def t(self, x, y, s, cls='t-lbl', anchor='start', rot=None):
        r = f' transform="rotate({rot} {x} {y})"' if rot is not None else ''
        self.text.append(f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}"{r}>{esc(s)}</text>')

    def raw(self, s):
        self.top.append(s)

    def render(self, w, h, label, cls='dia'):
        body = '\n'.join(self.boxes + self.wires + self.top + self.text)
        return (f'<svg class="{cls}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}" '
                f'xmlns="http://www.w3.org/2000/svg">\n{body}\n</svg>')


# ---------------------------------------------------------------- figure 1: the whole mule

def schematic():
    s = Svg()
    W, H = 1600, 1070

    # --- drive power: pack -> Y-harness -> two ESCs
    s.box(20, 40, 190, 84)
    s.t(32, 66, 'Drive pack', 't-title'); s.t(32, 86, 'Zeee 2S 5200 · T-plug', 't-sub'); s.t(32, 103, '7.4 V, 8.4 full', 't-sub')
    s.wire([(210, 82), (470, 82)], 'pack')
    s.wire([(380, 82), (380, 232), (470, 232)], 'pack')
    s.dot(380, 82, 'pack')
    s.t(388, 150, 'Y-harness', 't-lbl'); s.t(388, 166, 'T-plug,', 't-note'); s.t(388, 180, 'parallel', 't-note')
    s.t(222, 74, '+ and −', 't-note')

    for (y, name, sub2) in ((30, 'Left ESC', 'red BEC lead → PCA V+'), (180, 'Right ESC', 'red BEC lead: left off')):
        s.box(470, y, 250, 110)
        s.t(482, y + 24, name, 't-title')
        s.t(482, y + 44, 'INJORA brushed · own switch', 't-sub')
        s.t(482, y + 61, 'battery jumper on LiPo', 't-sub')
        s.t(482, y + 78, sub2, 't-sub')

    # --- motor power: each ESC's two outputs, each to two motors in parallel (2 mm bullets at the motor end)
    motors = (('FL', 'Front-left', 20, 'left'), ('RL', 'Rear-left', 140, 'left'),
              ('FR', 'Front-right', 300, 'right'), ('RR', 'Rear-right', 420, 'right'))
    for code, name, y, side in motors:
        s.box(1300, y, 190, 100)
        s.t(1312, y + 22, f'{name} ({code})', 't-title')
        s.t(1312, y + 40, 'JGB37-520 · 330 rpm', 't-sub')
        s.t(1312, y + 57, f'{side} ESC · 6-pin plug', 't-sub')
        s.t(1312, y + 74, 'red, white = motor', 't-sub')
        s.t(1312, y + 91, 'blue, black, yellow, green', 't-sub')

    # left ESC: out 1 -> red bus x 1200 (FL 48, RL 168); out 2 -> white bus x 1170 (FL 72, RL 192)
    s.wire([(720, 60), (1200, 60)], 'motor'); s.wire([(1200, 48), (1200, 168)], 'motor')
    s.wire([(720, 95), (1170, 95)], 'motor'); s.wire([(1170, 72), (1170, 192)], 'motor')
    for y in (48, 168):
        s.wire([(1200, y), (1300, y)], 'motor')
    for y in (72, 192):
        s.wire([(1170, y), (1300, y)], 'motor')
    s.dot(1200, 60, 'motor'); s.dot(1170, 95, 'motor')
    # right ESC: out 1 -> red bus (FR 328, RR 448); out 2 -> white bus (FR 352, RR 472)
    s.wire([(720, 210), (1200, 210), (1200, 448)], 'motor')
    s.wire([(720, 245), (1170, 245), (1170, 472)], 'motor')
    for y in (328, 448):
        s.wire([(1200, y), (1300, y)], 'motor')
    for y in (352, 472):
        s.wire([(1170, y), (1300, y)], 'motor')
    for x, y in ((1200, 328), (1170, 352)):
        s.dot(x, y, 'motor')
    for y in (48, 168, 328, 448):
        s.t(1296, y - 4, 'red', 't-note', 'end')
    for y in (72, 192, 352, 472):
        s.t(1296, y - 4, 'white', 't-note', 'end')
    s.t(730, 54, 'blue*', 't-note'); s.t(730, 89, 'yellow*', 't-note')
    s.t(730, 204, 'blue*', 't-note'); s.t(730, 239, 'yellow*', 't-note')
    s.t(1020, 54, 'motor power · 16 AWG · 2 mm bullets', 't-note', 'middle')
    s.t(1020, 204, 'two motors in parallel on each ESC', 't-note', 'middle')

    # encoder cables: motor's right edge -> nested lanes down to the ESP32's top
    for (code, _, y, _), lane in zip(motors, (1578, 1564, 1550, 1536)):
        s.wire([(1490, y + 76), (lane, y + 76), (lane, 770)], 'enc')
        s.t(1494, y + 70, 'encoder', 't-note')

    # --- the Pi, the PCA9685, and the wires between them
    s.box(470, 380, 270, 320)
    right_pins = ((420, '1 · 3.3 V'), (445, '3 · SDA'), (470, '5 · SCL'), (495, '9 · GND'),
                  (545, '11 · GPIO 17'), (570, '13 · GPIO 27'), (620, '17 · 3.3 V'))
    left_pins = ((420, '2 · 5 V'), (445, '4 · 5 V'), (470, '6 · GND'), (495, '14 · GND'),
                 (560, '10 · RXD'), (585, '20 · GND'))
    for y, lab in right_pins:
        s.t(732, y + 4, lab, 't-pin', 'end')
    for y, lab in left_pins:
        s.t(478, y + 4, lab, 't-pin')
    s.t(605, 652, 'Raspberry Pi 5', 't-title', 'middle')
    s.t(605, 670, 'M.2 HAT+ · Hailo-8L', 't-sub', 'middle')
    s.t(540, 692, 'camera', 't-pin', 'middle'); s.t(700, 692, 'USB', 't-pin', 'middle')

    s.box(880, 400, 220, 240)
    for y, lab in ((420, 'VCC'), (445, 'SDA'), (470, 'SCL'), (495, 'GND'), (545, 'OE')):
        s.t(888, y + 4, lab, 't-pin')
    s.t(960, 418, 'ch 1', 't-pin', 'middle'); s.t(1020, 418, 'ch 0', 't-pin', 'middle'); s.t(1080, 418, 'V+', 't-pin', 'middle')
    s.t(925, 632, 'OE', 't-pin', 'middle'); s.t(1030, 632, 'far header', 't-pin', 'middle')
    s.t(1040, 530, 'PCA9685', 't-title', 'middle')
    s.t(1040, 548, 'I²C 0x40', 't-sub', 'middle')
    s.t(1040, 566, 'OE high =', 't-sub', 'middle'); s.t(1040, 582, 'outputs off', 't-sub', 'middle')

    s.wire([(740, 420), (880, 420)], '3v')
    s.wire([(740, 445), (880, 445)], 'sda')
    s.wire([(740, 470), (880, 470)], 'scl')
    s.wire([(740, 495), (880, 495)], 'gnd')
    for y, c in ((420, 'orange'), (445, 'green'), (470, 'blue'), (495, 'black')):
        s.t(845, y - 4, c, 't-note', 'middle')
    # OE gate: GPIO 17 -> (stop button, later) -> OE; pull-up 3.3 V -> 1 k -> OE (far header)
    s.wire([(740, 545), (880, 545)], 'sig')
    s.wire([(740, 620), (770, 620), (770, 672), (925, 672), (925, 640)], '3v')
    s.resistor(812, 672, '3v')
    s.t(829, 696, '1 kΩ pull-up · white', 't-note', 'middle')
    # GPIO 27 reads the OE line past the button (later)
    s.wire([(740, 570), (855, 570), (855, 545)], 'sig', later=True)
    s.resistor(772, 570, 'sig', later=True, w=30)
    s.t(787, 592, '1 kΩ*', 't-note', 'middle')
    s.dot(855, 545, 'sig')

    # ESC leads to the PCA: left -> ch 0 (+ red BEC -> V+), right -> ch 1
    s.wire([(720, 112), (800, 112), (800, 342), (1080, 342), (1080, 400)], '5v')
    s.wire([(720, 126), (790, 126), (790, 350), (1020, 350), (1020, 400)], 'sig')
    s.wire([(720, 268), (760, 268), (760, 370), (960, 370), (960, 400)], 'sig')
    s.t(812, 296, 'left ESC lead: orange → ch 0,', 't-note')
    s.t(812, 311, 'brown → GND; red (BEC 5 V) → V+', 't-note')
    s.t(812, 364, 'right ESC lead → ch 1', 't-note')

    # --- the Pi's power: its own pack -> Mini560 Pro -> pins 2/4 (5 V), 6/14 (GND)
    s.box(20, 715, 190, 85)
    s.t(32, 741, 'Pi pack', 't-title'); s.t(32, 761, 'Zeee 2S 5200 · T-plug', 't-sub'); s.t(32, 778, 'never joined to the drive pack', 't-sub')
    s.wire([(210, 757), (270, 757)], 'pack')
    s.box(270, 715, 150, 85)
    s.t(282, 741, 'Mini560 Pro', 't-title'); s.t(282, 761, '5 V step-down', 't-sub'); s.t(282, 778, 'meter it first', 't-sub')
    s.wire([(420, 735), (440, 735), (440, 420), (470, 420)], '5v')
    s.wire([(440, 445), (470, 445)], '5v'); s.dot(440, 445, '5v')
    s.wire([(420, 780), (455, 780), (455, 470), (470, 470)], 'gnd')
    s.wire([(455, 495), (470, 495)], 'gnd'); s.dot(455, 495, 'gnd')
    s.t(428, 728, '5 V', 't-note'); s.t(428, 796, 'GND', 't-note')

    s.box(20, 830, 140, 56)
    s.t(30, 852, 'LiPo alarm', 't-title'); s.t(30, 872, 'beeps at 3.5 V a cell', 't-sub')
    s.wire([(90, 800), (90, 830)], 'pack')
    s.t(96, 819, 'balance plug', 't-note')

    # later: INA219 inline on pack +, I2C off the PCA's far header
    s.box(170, 860, 150, 74, later=True)
    s.t(180, 882, 'INA219 (later)', 't-title'); s.t(180, 900, 'A0 bridged → 0x41', 't-sub'); s.t(180, 917, 'Vin+ / Vin− in pack +', 't-sub')
    s.wire([(240, 860), (240, 757)], 'pack', later=True)
    s.dot(240, 757, 'pack')
    s.wire([(320, 900), (975, 900), (975, 640)], 'sda', later=True)
    s.t(520, 894, '4 thin wires: VCC, SDA, SCL, GND → PCA far header', 't-note')

    # later: EN switch
    s.box(330, 830, 116, 40, later=True)
    s.t(340, 848, 'EN switch*', 't-pin'); s.t(340, 863, 'to GND = Pi off', 't-note')
    s.wire([(345, 800), (345, 830)], 'gnd', later=True)

    # later: IMU on its own serial wire
    s.box(200, 535, 180, 90, later=True)
    s.t(208, 557, 'BNO085 IMU', 't-title'); s.t(208, 575, 'serial (UART-RVC)', 't-sub'); s.t(208, 593, 'P0 → its own 3Vo*', 't-sub')
    s.t(208, 612, 'later', 't-sub')
    for y, lab in ((560, 'TX'), (585, 'GND'), (610, 'VIN')):
        s.t(372, y + 4, lab, 't-pin', 'end')
    s.wire([(380, 560), (470, 560)], 'sig', later=True)
    s.wire([(380, 585), (470, 585)], 'gnd', later=True)
    s.wire([(440, 610), (380, 610)], '5v', later=True)
    s.dot(440, 610, '5v')

    # stop button on the OE gate (later): drawn over the GPIO 17 wire
    s.raw('<rect class="box later" x="772" y="533" width="58" height="24" rx="5"/>')
    s.t(801, 549, 'STOP*', 't-pin', 'middle')
    s.t(801, 527, 'stop button (later)', 't-note', 'middle')

    # camera (when it goes on)
    s.box(470, 760, 160, 64, later=True)
    s.t(480, 782, 'IMX219 120°', 't-title'); s.t(480, 800, 'nose camera', 't-sub'); s.t(480, 816, 'when it goes on', 't-sub')
    s.wire([(540, 700), (540, 760)], 'cable', later=True)
    s.t(548, 738, '22-pin ribbon', 't-note')

    # ESP32: USB from the Pi; the encoders
    s.wire([(700, 700), (700, 1010), (1180, 1010)], 'cable')
    s.t(940, 1002, 'USB-A → micro-USB: 5 V in, counts out (115200 serial)', 't-note', 'middle')
    s.box(1180, 770, 410, 280)
    s.t(1196, 796, 'ESP32 DevKit (38-pin)', 't-title')
    s.t(1196, 814, 'counts all four encoders', 't-sub')
    rows = (('FL', '32', '33', ''), ('RL', '25', '26', ''), ('FR', '23', '22', 'wired now'), ('RR', '18', '19', ''))
    for i, (code, a, b, note) in enumerate(rows):
        y = 846 + 22 * i
        s.t(1196, y, code, 't-pin')
        s.t(1230, y, f'yellow → {a}', 't-pin')
        s.t(1340, y, f'green → {b}', 't-pin')
        if note:
            s.t(1440, y, note, 't-note')
    s.t(1196, 940, 'all four blue  → 3V3 (one join)', 't-pin')
    s.t(1196, 962, 'all four black → GND', 't-pin')
    s.t(1196, 990, 'pins: see the board drawing below', 't-sub')

    # --- legend
    s.box(20, 160, 330, 352, cls='legend')
    s.t(34, 184, 'Wires', 't-title')
    items = (('pack', False, 'pack, 6 to 8.4 V (+ and − pair)'), ('motor', False, 'ESC to motor (+ and − pair)'),
             ('5v', False, '5 V'), ('3v', False, '3.3 V'), ('gnd', False, 'ground'),
             ('sda', False, 'I²C data (SDA)'), ('scl', False, 'I²C clock (SCL)'),
             ('sig', False, 'signal: PWM, OE, serial'), ('enc', False, 'encoder cable, 4 wires'),
             ('cable', False, 'USB, camera ribbon'), ('sig', True, 'dashed: later, not Saturday'))
    for i, (kind, later, lab) in enumerate(items):
        y = 210 + 25 * i
        s.raw(f'<line class="w w-{kind}{" later" if later else ""}" x1="34" y1="{y}" x2="84" y2="{y}"/>')
        s.t(96, y + 4, lab, 't-lbl')
    s.raw('<circle class="dot d-gnd" cx="59" cy="488" r="4.2"/>')
    s.t(96, 492, 'a dot is a join; crossings don’t touch', 't-lbl')
    s.t(34, 506, '* a guess: see the list below', 't-note')

    return s.render(W, H, 'The mule wired: the drive pack runs both ESCs through a Y-harness, each ESC drives two motors '
                          'in parallel, the PCA9685 sends their throttle from the Pi, the Pi runs on its own pack through a 5 V '
                          'regulator, and the ESP32 counts the four encoders over USB.')


# ---------------------------------------------------------------- figure 2: the ESP32's header, as it sits in its box

ESP_LEFT = ['GND', '23', '22', 'TX', 'RX', '21', 'GND', '19', '18', '5', '17', '16', '4', '0', '2', '15', 'D1', 'D0', 'CLK']
ESP_RIGHT = ['3V3', 'EN', 'VP', 'VN', '34', '35', '32', '33', '25', '26', '27', '14', '12', 'GND', '13', 'D2', 'D3', 'CMD', '5V']
# pin -> (insulation colour, what lands there)
ESP_USED = {('L', 0): ('black', 'all four black (GND)'), ('L', 1): ('yellow', 'FR yellow'), ('L', 2): ('green', 'FR green'),
            ('L', 7): ('green', 'RR green'), ('L', 8): ('yellow', 'RR yellow'),
            ('R', 0): ('blue', 'all four blue (3V3)'), ('R', 6): ('yellow', 'FL yellow'), ('R', 7): ('green', 'FL green'),
            ('R', 8): ('yellow', 'RL yellow'), ('R', 9): ('green', 'RL green')}


def esp_header():
    s = Svg()
    W, H = 760, 640
    xl, xr, y0, p = 276, 484, 96, 24
    s.box(236, 40, 288, 560, cls='board')
    s.raw('<rect class="module" x="328" y="48" width="104" height="150" rx="4"/>')
    s.t(380, 118, 'module', 't-pin', 'middle'); s.t(380, 134, 'toward the', 't-note', 'middle'); s.t(380, 148, 'motor end', 't-note', 'middle')
    s.raw('<rect class="module" x="352" y="580" width="56" height="28" rx="3"/>')
    s.t(380, 626, 'micro-USB end (to the Pi)', 't-pin', 'middle')
    for side, names, x in (('L', ESP_LEFT, xl), ('R', ESP_RIGHT, xr)):
        for i, n in enumerate(names):
            y = y0 + i * p
            used = ESP_USED.get((side, i))
            spare_gnd = n == 'GND' and not used
            cls = f'pin ins-{used[0]}' if used else ('pin spare' if spare_gnd else 'pin')
            s.raw(f'<rect class="{cls}" x="{x - 7}" y="{y - 7}" width="14" height="14" rx="2"/>')
            s.t(x + (14 if side == 'L' else -14), y + 4, n, 't-pin' if (used or spare_gnd) else 't-pinoff',
                'start' if side == 'L' else 'end')
            if used:
                xe = 40 if side == 'L' else 720
                s.raw(f'<line class="halo" x1="{x}" y1="{y}" x2="{xe}" y2="{y}"/>')
                s.raw(f'<line class="ins ins-{used[0]}" x1="{x - (9 if side == "L" else -9)}" y1="{y}" x2="{xe}" y2="{y}"/>')
                s.t(xe + (0 if side == 'L' else 0), y - 5, used[1], 't-lbl', 'start' if side == 'L' else 'end')
            elif spare_gnd:
                s.t(x + (-14 if side == 'L' else 14), y + 4, 'spare GND', 't-note', 'end' if side == 'L' else 'start')
    # what's been checked on his board: the top six rows each side; below the line, the standard layout
    yd = y0 + 5 * p + p // 2
    s.raw(f'<line class="divider" x1="236" y1="{yd}" x2="524" y2="{yd}"/>')
    s.t(380, 26, 'Seen from above, pins up, as it sits in its box', 't-sub', 'middle')
    s.t(24, 176, '↑ top six each side:', 't-note'); s.t(24, 190, 'metered on your board', 't-note')
    s.t(24, 204, '(Dec 1)', 't-note')
    s.t(24, 244, '↓ standard 38-pin layout*', 't-note')
    s.t(24, 380, 'Read the silkscreen', 't-note'); s.t(24, 394, 'before plugging', 't-note')
    return s.render(W, H, 'The ESP32 seen from above as it sits in its box: front-right on 23 and 22, rear-right on 18 and 19, '
                          'front-left on 32 and 33, rear-left on 25 and 26, all blue wires on 3V3, all black on GND.', cls='dia narrow')


# ---------------------------------------------------------------- figure 3: the Pi's header, pins 1 to 20

PI_PINS = {  # pin: (kind, label line 1, later)
    1: ('3v', 'PCA VCC', False), 2: ('5v', '5 V in', False), 3: ('sda', 'PCA SDA', False), 4: ('5v', '5 V in', False),
    5: ('scl', 'PCA SCL', False), 6: ('gnd', 'GND in', False), 9: ('gnd', 'PCA GND', False), 10: ('sig', 'IMU TX', True),
    11: ('sig', 'OE gate', False), 13: ('sig', 'OE sense*', True), 14: ('gnd', 'GND in', False), 17: ('3v', 'pull-up', False),
    20: ('gnd', 'IMU GND', True)}


def pi_header():
    s = Svg()
    W, H = 760, 300
    x0, pitch, ytop, ybot = 130, 56, 118, 170
    s.box(96, 98, 568, 94, cls='board')
    for k in range(10):
        x = x0 + k * pitch
        for pin, y, above in ((2 * k + 2, ytop, True), (2 * k + 1, ybot, False)):
            used = PI_PINS.get(pin)
            cls = f'pin p-{used[0]}{" later" if used[2] else ""}' if used else 'pin'
            sq = 'rx="1"' if pin != 1 else 'rx="0"'
            s.raw(f'<rect class="{cls}" x="{x - 10}" y="{y - 10}" width="20" height="20" {sq}/>')
            if above:
                s.t(x, y - 46, str(pin), 't-pin' if used else 't-pinoff', 'middle')
                if used:
                    s.t(x, y - 31, used[1], 't-note', 'middle')
            else:
                s.t(x, y + 38, str(pin), 't-pin' if used else 't-pinoff', 'middle')
                if used:
                    s.t(x, y + 53, used[1], 't-note', 'middle')
    s.t(52, 148, 'SD card', 't-note', 'middle'); s.t(52, 162, 'end', 't-note', 'middle')
    s.t(712, 140, 'pins 21–40', 't-note', 'middle'); s.t(712, 154, 'stay free', 't-note', 'middle'); s.t(712, 168, '(USB end)', 't-note', 'middle')
    s.t(380, 260, 'Pin 1 is the square pad. Dashed: later. Even pins run along the board edge.', 't-sub', 'middle')
    return s.render(W, H, 'The Pi 5 header, pins 1 to 20: 1, 3, 5, 9 to the PCA9685; 11 the OE gate; 17 the pull-up; '
                          '2 and 4 take 5 V, 6 and 14 ground from the regulator; 10, 13 and 20 come later.', cls='dia narrow')


# ---------------------------------------------------------------- the wire list

NOW, SAT, LATER = 'On now', 'Saturday', 'Later'
WIRES = [
    ('Drive power', [
        ('Drive pack, T-plug', 'Y-harness, then each ESC’s battery lead', 'T-plug leads', SAT, 'Check the Y-harness came: it wasn’t in the Nov 21 photos'),
        ('Each ESC’s battery jumper', 'LiPo, not NiMH', 'jumper', SAT, 'The tank lost two packs on the NiMH setting'),
    ]),
    ('Motors', [
        ('Left ESC, blue*', 'FL red and RL red', '16 AWG, 2 mm bullets', SAT, ''),
        ('Left ESC, yellow*', 'FL white and RL white', '16 AWG, 2 mm bullets', SAT, ''),
        ('Right ESC, blue*', 'FR red and RR red', '16 AWG, 2 mm bullets', SAT, 'Right side reads reversed: a code flag, not a rewire'),
        ('Right ESC, yellow*', 'FR white and RR white', '16 AWG, 2 mm bullets', SAT, ''),
    ]),
    ('ESCs to the PCA9685', [
        ('Left ESC 3-pin lead', 'ch 0: orange on signal, brown on GND', 'servo lead', SAT, 'The lead sits on ch 1 since the Dec 1 bench'),
        ('Right ESC 3-pin lead', 'ch 1: orange on signal, brown on GND', 'servo lead', SAT, ''),
        ('Left ESC red (BEC 5 V)', 'PCA V+ terminal', 'servo lead', NOW, 'Only servos use V+; none on the mule yet'),
        ('Right ESC red (BEC 5 V)', 'nothing: left off, taped', '-', NOW, 'Two BECs joined fight each other'),
    ]),
    ('Pi to the PCA9685', [
        ('Pi pin 1 (3.3 V)', 'PCA VCC', 'orange', NOW, 'All six checked wire by wire in July; the PCA answered at 0x40 on Dec 1'),
        ('Pi pin 3 (SDA)', 'PCA SDA', 'green', NOW, ''),
        ('Pi pin 5 (SCL)', 'PCA SCL', 'blue', NOW, ''),
        ('Pi pin 9 (GND)', 'PCA GND', 'black', NOW, ''),
        ('Pi pin 11 (GPIO 17)', 'PCA OE, near header', 'jumper', NOW, 'Stopped a turning motor in 0.88 s on Dec 1'),
        ('Pi pin 17 (3.3 V)', '1 kΩ, then PCA OE, far header', 'white', NOW, 'Locks the outputs whenever the Pi isn’t driving pin 11 low'),
    ]),
    ('Stop button', [
        ('Pi pin 11', 'latching stop button, then PCA OE', 'replaces the jumper', LATER, 'Needs the Control code first'),
        ('Pi pin 13 (GPIO 27)', '1 kΩ*, then the OE wire past the button', 'Dupont', LATER, 'So the Pi sees a press'),
    ]),
    ('Pi power', [
        ('Pi pack +, T-plug', 'Mini560 Pro IN+', '16 AWG', SAT, 'After the regulator reads 5.0 to 5.25 V with nothing on it'),
        ('Pi pack −, T-plug', 'Mini560 Pro IN−', '16 AWG', SAT, ''),
        ('Mini560 OUT+', 'Pi pins 2 and 4 (5 V)', '16 AWG to Dupont tails', SAT, 'Two pins share the current'),
        ('Mini560 OUT−', 'Pi pins 6 and 14 (GND)', '16 AWG to Dupont tails', SAT, ''),
        ('Pi pack balance plug', 'LiPo alarm', 'plugs in', SAT, 'The regulator has no cutoff; the alarm is the only warning'),
        ('Mini560 EN*', 'switch, then GND', 'thin wire', LATER, 'Only if the board has an EN pad'),
    ]),
    ('INA219 (the Pi watching its own pack)', [
        ('Pi pack + wire', 'INA219 Vin+, then Vin− to Mini560 IN+', '16 AWG', LATER, 'Bridge A0 first: 0x41, off the PCA’s 0x40'),
        ('INA219 VCC, SDA, SCL, GND', 'PCA far header, same names', '4 thin wires', LATER, 'VCC is the 3.3 V header pin, never Vin+'),
    ]),
    ('IMU', [
        ('BNO085 TX (its SDA pin)', 'Pi pin 10 (RXD)', 'Dupont', LATER, 'UART-RVC needs dtparam=uart0 on the Pi*'),
        ('BNO085 GND', 'Pi pin 20', 'Dupont', LATER, ''),
        ('BNO085 VIN', 'Mini560 5 V', 'Dupont', LATER, ''),
        ('BNO085 P0', 'its own 3Vo pin*', 'jumper', LATER, 'Selects serial mode'),
    ]),
    ('ESP32 and the encoders', [
        ('Pi USB-A port', 'ESP32 micro-USB', 'USB cable', NOW, 'Power in, counts out'),
        ('FR yellow, green', 'GPIO 23, 22', '6-pin cable', NOW, 'Counted 1,300 a turn on Dec 1'),
        ('FL yellow, green', 'GPIO 32, 33', '6-pin cable', SAT, ''),
        ('RR yellow, green', 'GPIO 18, 19', '6-pin cable', SAT, ''),
        ('RL yellow, green', 'GPIO 25, 26', '6-pin cable', SAT, ''),
        ('All four blue', '3V3, one join', 'Wago, mini breadboard or twist', SAT, 'Only one 3V3 pin'),
        ('All four black', 'GND', 'same', SAT, 'Or spread over the spare GND pins'),
    ]),
    ('Camera', [
        ('IMX219 120°', 'Pi camera socket', '22-pin ribbon', LATER, 'Pi config still says ov5647: switch to imx219'),
    ]),
]

GUESSES = [
    ('Which ESC wire red goes on', 'The drawing says blue. Use whichever the front-right’s red was on at the bench, the same on all four. If they differ, one motor fights its partner.'),
    ('ESP32 pins past the top six', 'Your board’s top six each side were metered on Dec 1; 32, 33, 25, 26, 18, 19 and the spare GNDs come from the standard 38-pin layout. Read the silkscreen.'),
    ('The three new motors’ plug colours', 'Read off the front-right only. Check red and white on each before power: red and white on an ESP32 pin would kill it.'),
    ('Mini560 Pro EN pad', 'Not seen yet. No pad, no EN switch: unplug the pack instead.'),
    ('The 1 kΩ on the GPIO 27 sense line', 'A sensible value, not computed. Later anyway.'),
    ('IMU P0 to its own 3Vo, and dtparam=uart0', 'Adafruit ties P0 to the Pi’s 3 V; both are from memory. Bench-check when the IMU goes on.'),
]

DANGERS = [
    ('Red and white carry the pack', 'Only the ESC’s motor wires touch them. Blue, black, yellow and green go to the ESP32 only.'),
    ('Meter the regulator before the Pi', '5.0 to 5.25 V with nothing on it. The bag marked “MINI560 12V” stays off the robot: it would put about 8 V on the Pi’s 5 V pins.'),
    ('5 V into the header skips the Pi’s protection', 'No fuse, no reverse-polarity guard. Check + is on pins 2 and 4 with the meter before plugging.'),
    ('One BEC on the PCA, never two', 'The right ESC’s red stays off.'),
    ('The two packs never meet', 'Their grounds join through the ESC leads, the PCA and the Pi. That’s fine and needed. Their + wires stay apart.'),
]


def wire_table():
    rows = []
    for group, items in WIRES:
        rows.append(f'<tr class="grp"><th colspan="5" scope="colgroup">{esc(group)}</th></tr>')
        for frm, to, what, when, note in items:
            tag = {NOW: 'now', SAT: 'sat', LATER: 'later'}[when]
            rows.append(f'<tr><td>{esc(frm)}</td><td>{esc(to)}</td><td>{esc(what)}</td>'
                        f'<td><span class="st st-{tag}">{esc(when)}</span></td><td class="note">{esc(note)}</td></tr>')
    return '\n'.join(rows)


def counts():
    c = {NOW: 0, SAT: 0, LATER: 0}
    for _, items in WIRES:
        for it in items:
            c[it[3]] += 1
    return c


# ---------------------------------------------------------------- page

CSS_TOKENS = """
:root{
  --bg:#f4f6f4; --panel:#ffffff; --fg:#1b2329; --muted:#56636c; --line:#c8d0cc; --accent:#1d6b48; --accent-soft:#e2efe8;
  --warn:#b3261e; --warn-soft:#fbe9e7;
  --w-pack:#8e24aa; --w-motor:#8a5526; --w-5v:#d32f2f; --w-3v:#d97706; --w-gnd:#6b7680; --w-sda:#2e7d32; --w-scl:#1565c0;
  --w-sig:#00838f; --w-cable:#3b4650;
  --ins-black:#1b2329; --ins-yellow:#d4a300; --ins-green:#2e9d4a; --ins-blue:#2f6fd6;
  --board:#e4ece7; --module:#cfd6d2;
  --sans:"IBM Plex Sans",system-ui,-apple-system,"Segoe UI",sans-serif; --mono:"IBM Plex Mono",ui-monospace,Consolas,monospace;
}
"""
CSS_DARK = """
@media (prefers-color-scheme: dark){ :root:not([data-theme="light"]){ DARK } }
:root[data-theme="dark"]{ DARK }
""".replace('DARK', """--bg:#101613; --panel:#17201b; --fg:#e3e9e5; --muted:#9aa7a0; --line:#2d3a33; --accent:#63c08f; --accent-soft:#1c2e24;
  --warn:#ff8a80; --warn-soft:#2e1b19;
  --w-pack:#d39ae0; --w-motor:#d6a46f; --w-5v:#ff8a80; --w-3v:#ffb74d; --w-gnd:#9aa4ad; --w-sda:#81c784; --w-scl:#6fb3f7;
  --w-sig:#4dd0e1; --w-cable:#c4ccd2;
  --ins-black:#e3e9e5; --ins-yellow:#ffd54f; --ins-green:#81c784; --ins-blue:#7fb0ff;
  --board:#1d2a23; --module:#2a3830; color-scheme:dark;""")

CSS_SVG = """
svg.dia{display:block;width:100%;height:auto;font-family:var(--sans)}
.box{fill:var(--panel);stroke:var(--muted);stroke-width:1.2}
.box.later{stroke-dasharray:6 4}
.legend{fill:var(--panel);stroke:var(--line);stroke-width:1}
.board{fill:var(--board);stroke:var(--muted);stroke-width:1.2}
.module{fill:var(--module);stroke:var(--muted);stroke-width:1}
.edge{stroke:var(--muted);stroke-width:1.5;stroke-dasharray:2 4}
.divider{stroke:var(--accent);stroke-width:1.5;stroke-dasharray:5 4}
.halo{fill:none;stroke:var(--bg);stroke-width:9;stroke-linecap:butt;stroke-linejoin:round}
.gap{fill:var(--bg)}
.w{fill:none;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}
.w.later{stroke-dasharray:7 5}
.w-pack{stroke:var(--w-pack);stroke-width:3.6} .w-motor{stroke:var(--w-motor);stroke-width:3.6}
.w-5v{stroke:var(--w-5v)} .w-3v{stroke:var(--w-3v)} .w-gnd{stroke:var(--w-gnd)} .w-sda{stroke:var(--w-sda)}
.w-scl{stroke:var(--w-scl)} .w-sig{stroke:var(--w-sig)} .w-enc{stroke:var(--w-sig);stroke-width:5.5;stroke-opacity:.75}
.w-cable{stroke:var(--w-cable);stroke-width:5.5;stroke-opacity:.6}
.dot{stroke:var(--bg);stroke-width:1.5}
.d-pack{fill:var(--w-pack)} .d-motor{fill:var(--w-motor)} .d-5v{fill:var(--w-5v)} .d-gnd{fill:var(--w-gnd)} .d-sig{fill:var(--w-sig)}
.pin{fill:var(--panel);stroke:var(--muted);stroke-width:1}
.pin.spare{stroke:var(--w-gnd);stroke-width:2}
.pin.later{stroke-dasharray:3 2}
.p-3v{fill:var(--w-3v)} .p-5v{fill:var(--w-5v)} .p-gnd{fill:var(--w-gnd)} .p-sda{fill:var(--w-sda)} .p-scl{fill:var(--w-scl)} .p-sig{fill:var(--w-sig)}
.pin.p-sig.later,.pin.p-gnd.later{fill-opacity:.35;stroke:var(--fg)}
.ins{stroke-width:4;stroke-linecap:round}
.ins-black{stroke:var(--ins-black)} .ins-yellow{stroke:var(--ins-yellow)} .ins-green{stroke:var(--ins-green)} .ins-blue{stroke:var(--ins-blue)}
rect.ins-black{fill:var(--ins-black);stroke:none} rect.ins-yellow{fill:var(--ins-yellow);stroke:none}
rect.ins-green{fill:var(--ins-green);stroke:none} rect.ins-blue{fill:var(--ins-blue);stroke:none}
.t-title{font:600 15px var(--sans);fill:var(--fg)}
.t-sub{font:12.5px var(--sans);fill:var(--muted)}
.t-pin{font:500 12.5px var(--mono);fill:var(--fg)}
.t-pinoff{font:12px var(--mono);fill:var(--muted);opacity:.7}
.t-lbl{font:13px var(--sans);fill:var(--fg);paint-order:stroke;stroke:var(--bg);stroke-width:4px;stroke-linejoin:round}
.t-note{font:11.5px var(--sans);fill:var(--muted);paint-order:stroke;stroke:var(--bg);stroke-width:4px;stroke-linejoin:round}
"""

PAGE_CSS = """
body{background:var(--bg);color:var(--fg);font:15px/1.55 var(--sans);
  padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:28px 56px}
.wrap{max-width:1180px;margin:0 auto;display:grid;gap:36px}
header{display:grid;gap:8px}
.eyebrow{font:600 12px var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--accent)}
h1{font:600 clamp(28px,4vw,40px)/1.1 var(--sans);margin:0;text-wrap:balance}
h2{font:600 21px/1.25 var(--sans);margin:0 0 12px;text-wrap:balance}
.lede{max-width:68ch;margin:0;color:var(--muted)}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.st{display:inline-block;font:600 12px var(--mono);padding:2px 8px;border-radius:999px;white-space:nowrap}
.st-now{background:var(--accent-soft);color:var(--accent)} .st-sat{background:var(--fg);color:var(--bg)}
.st-later{border:1px dashed var(--muted);color:var(--muted)}
figure{margin:0;display:grid;gap:10px}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;border:1px solid var(--line);border-radius:10px;background:var(--bg)}
.scroll svg.dia{min-width:1100px}
.scroll svg.narrow{min-width:560px;max-width:760px;margin:0 auto}
figcaption{color:var(--muted);font-size:14px;max-width:80ch}
.two{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,520px),1fr));gap:24px}
.two>figure{min-width:0}
.danger{border:1.5px solid var(--warn);background:var(--warn-soft);border-radius:10px;padding:16px 18px}
.danger h2{color:var(--warn)}
dl{margin:0;display:grid;gap:10px}
dt{font-weight:600} dd{margin:2px 0 0;color:var(--fg);max-width:75ch}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:14px 28px}
.tablewrap{overflow-x:auto;border:1px solid var(--line);border-radius:10px}
table{border-collapse:collapse;width:100%;min-width:760px;font-size:14px}
th,td{text-align:left;padding:7px 12px;border-bottom:1px solid var(--line);vertical-align:top}
thead th{font:600 12px var(--mono);letter-spacing:.06em;text-transform:uppercase;color:var(--muted);background:var(--panel)}
tr.grp th{background:var(--accent-soft);color:var(--fg);font:600 13px var(--sans)}
td.note{color:var(--muted)}
.foot{color:var(--muted);font-size:13px}
code{font-family:var(--mono);font-size:.92em}
"""


def page():
    c = counts()
    return f"""<title>Mule Wiring</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@400;600&display=swap">
<style>
/* Layout: one bench sheet; the schematic first, then the two headers side by side, then the wire list. */
{CSS_TOKENS}{CSS_DARK}{PAGE_CSS}{CSS_SVG}
</style>
<div class="wrap">
<header>
  <div class="eyebrow">Scorpion mule · wiring · 2026-12-04</div>
  <h1>Mule wiring</h1>
  <p class="lede">Every wire on the mule. Solid lines are what Saturday’s build has; dashed ones come later. One pack runs both
  ESCs, the other runs the Pi. Each ESC drives the two motors on its side in parallel, and the ESP32 counts all four encoders.</p>
  <div class="chips"><span class="st st-now">On now · {c[NOW]}</span><span class="st st-sat">Saturday · {c[SAT]}</span><span class="st st-later">Later · {c[LATER]}</span></div>
</header>

<figure>
  <div class="scroll">{schematic()}</div>
  <figcaption>The whole mule. The two packs share a ground (through the ESC leads, the PCA board and the Pi) but never a + wire.
  The ESCs see only throttle pulses from the PCA9685; the PCA’s OE line is the hardware gate, pulled high (outputs off) unless the
  Pi holds pin 11 low. Wires marked * rest on a guess, listed further down.</figcaption>
</figure>

<section class="danger">
  <h2>Five ways to kill a part</h2>
  <dl class="cols">{''.join(f'<div><dt>{esc(a)}</dt><dd>{esc(b)}</dd></div>' for a, b in DANGERS)}</dl>
</section>

<div class="two">
  <figure>
    <h2>The ESP32’s pins</h2>
    <div class="scroll">{esp_header()}</div>
    <figcaption>As it sits in its box. A motor’s yellow is its A channel, green its B. The firmware already lists all four
    motors (<code>firmware/esp32_encoders/main.py</code> in Control), so the new ones count as soon as they’re plugged in.</figcaption>
  </figure>
  <figure>
    <h2>The Pi’s header</h2>
    <div class="scroll">{pi_header()}</div>
    <figcaption>Pins 1 to 20. Nothing on the mule uses 21 to 40. The regulator’s two 5 V and two ground wires share the
    Pi’s current across four Dupont contacts.</figcaption>
  </figure>
</div>

<section>
  <h2>Every wire</h2>
  <div class="tablewrap"><table>
    <thead><tr><th scope="col">From</th><th scope="col">To</th><th scope="col">Wire</th><th scope="col">When</th><th scope="col">Note</th></tr></thead>
    <tbody>{wire_table()}</tbody>
  </table></div>
</section>

<section>
  <h2>Guesses to check (the * marks)</h2>
  <dl class="cols">{''.join(f'<div><dt>{esc(a)}</dt><dd>{esc(b)}</dd></div>' for a, b in GUESSES)}</dl>
</section>

<p class="foot">From process/decisions.md (Nov 8, Nov 27, Dec 1), the week plan’s Saturday steps, and FPVTank_Control’s HARDWARE.md.
Drawn by <code>builds/twin/mule_wiring.py</code>. Control’s HARDWARE.md still shows the October power plan.</p>
</div>
"""


def png_wrapper(svg, width):
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@400;600&display=swap">
<style>{CSS_TOKENS}{CSS_SVG}html,body{{margin:0;background:var(--bg)}} body{{padding:16px;width:{width}px}}
h1{{font:600 22px var(--sans);color:var(--fg);margin:0 0 8px}}</style></head><body>{svg}</body></html>"""


def render_png(html_path, png_path, w, h):
    subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=2',
                    f'--window-size={w},{h}', '--virtual-time-budget=4000', f'--screenshot={png_path}',
                    pathlib.Path(html_path).as_uri()], check=True, capture_output=True, timeout=120)


def main():
    os.makedirs(OUT, exist_ok=True)
    page_path = os.path.join(OUT, 'mule_wiring.html')
    with open(page_path, 'w', encoding='utf-8') as f:
        f.write(page())
    sch = os.path.join(OUT, '_schematic.html')
    with open(sch, 'w', encoding='utf-8') as f:
        f.write(png_wrapper('<h1>Mule wiring · solid = Saturday, dashed = later · * = a guess</h1>' + schematic(), 1600))
    pins = os.path.join(OUT, '_pins.html')
    with open(pins, 'w', encoding='utf-8') as f:
        f.write(png_wrapper('<h1>ESP32 pins (as in its box)</h1>' + esp_header().replace('class="dia narrow"', 'class="dia" style="width:760px"')
                            + '<h1 style="margin-top:12px">Pi header, pins 1–20</h1>'
                            + pi_header().replace('class="dia narrow"', 'class="dia" style="width:760px"'), 760))
    if os.path.exists(EDGE):
        render_png(sch, os.path.join(OUT, 'mule_wiring.png'), 1632, 1150)
        render_png(pins, os.path.join(OUT, 'mule_pins.png'), 792, 1060)
    print(page_path)
    print('counts', counts())


if __name__ == '__main__':
    main()
