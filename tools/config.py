"""Where everything lives -- the one file to edit when a path moves.

Every script starts by importing this. It puts tools/, builds/head-v2/fixes/ and the head-v2 generator on
sys.path, so a script runs from anywhere:  python builds/head-v2/checks/check_snap.py

A script finds this file by walking up from its own folder until it sees tools/config.py (the one line that
starts `sys.path.insert(0, str(next(p for p in pathlib.Path(__file__).resolve().parents ...`). It doesn't count
folders, so a script keeps working when its folder moves. Every folder that another folder reaches into has a
name below; scripts use the name, never the folder's spelling (docs/reorg-2026-11/PLAN.md, phase 1).

The generator lives in builds/head-v2/generator/ (moved from FPVTank_Control in phase B, 2026-09-27). Its
scripts find their output folders by relative paths (generators/../tree-parts-b), so the tree moved
whole. Bytecode caching stays off so no .pyc files land beside the generator."""
import os, sys

sys.dont_write_bytecode = True

TOOLS = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TOOLS)

# The camera head, v2, and the folders inside it that other code opens.
HEAD = os.path.join(REPO, 'builds', 'head-v2')
GENERATOR = os.path.join(HEAD, 'generator')
HEAD_CHECKS = os.path.join(HEAD, 'checks')

# The generator: tree_parts.py (variant A: servo and horn constants), tree_parts_b.py (variant B:
# the frame, the nest SDF B.fork, bearing and servo-stack numbers) and tree_parts.report (the mesh
# health report). CAMERA holds camera_dummy.step/.stl, which the generator builds.
GEN = os.path.join(GENERATOR, 'generators')
CAMERA = os.path.join(GENERATOR, 'camera')

# Zach's Fusion export the fixes apply to. His model is the source of truth; a new revision gets a
# new folder next to this one. FUSION stays on rev 1 because build_all.py and the rev-1 regression rows
# rebuild from it. His rev 2 (2026-09-27, fusion/rev2-2026-09-27/) already has those fixes booleaned in;
# its scripts read it directly (fixes/campost_rev2.py: BALL_PLUS, BALL_MINUS).
FUSION = os.path.join(HEAD, 'fusion', 'rev1-2026-09-24')
ZACH = {'ball_plus': 'BODY_NUMBA1 (1) (1).stl',
        'ball_minus': 'ball_minus_revised.stl',
        'post': 'ball_servo_post_revised.stl'}

# Everything the fixes write. Untracked: regenerate it, don't commit it.
OUT = os.path.join(HEAD, 'out')
PRINT = os.path.join(OUT, 'print')
FIXES = os.path.join(HEAD, 'fixes')

# The chassis: v1 as used on the robot (with Zach's body exports), v2 the Scorpion body designs.
CHASSIS1 = os.path.join(REPO, 'builds', 'chassis-v1')
CHASSIS2 = os.path.join(REPO, 'builds', 'chassis-v2')

# The requirement gauges (sim/gauges/README.md) and the research sims they build on. GAUGES_OUT is untracked.
GAUGES = os.path.join(REPO, 'sim', 'gauges')
GAUGES_OUT = os.path.join(GAUGES, 'out')
RESEARCH = os.path.join(REPO, 'research')
TUMBLE = os.path.join(RESEARCH, 'tumble')
# The search whose finalists the gauge pages show (sim/gauges/view.py, sim/gauges/export.py). The shape study since 2026-10-28,
# when G4-G7 went on the scorecard: its T3 is the design the targets are read against (the body search's before).
GAUGES_CURRENT = os.path.join(GAUGES_OUT, 'search_shape')


# The real twin (2026-11-03): printed parts that test the sim's numbers against the real robot. TWIN_OUT is untracked.
TWIN = os.path.join(REPO, 'builds', 'twin')
TWIN_OUT = os.path.join(TWIN, 'out')

# The check library and the print gate (process/checks/README.md), and the records the timeline page is built from.
CHECKS = os.path.join(REPO, 'process', 'checks')
DECISIONS = os.path.join(REPO, 'process', 'decisions.md')
AUDIT = os.path.join(REPO, 'process', 'audit')
TIMELINE = os.path.join(REPO, 'process', 'timeline')


# Zach's Creality K2 Pro: its stock Moonraker (Klipper's HTTP API), on his LAN, no login. tools/k2.py
# drives it. The address is what Creality Print found (deviceInfo.json); a DHCP change moves it. It is not
# committed: write PRINTER = 'http://<printer-ip>:7125' in tools/config_local.py (untracked; copy
# config_local.example.py), or set FPVTANK_PRINTER. Loaded by path from this folder, since scripts import
# config in different ways. None when neither is set; tools/k2.py then says so.
def _local(name):
    path = os.path.join(TOOLS, 'config_local.py')
    if os.path.isfile(path):
        import importlib.util
        spec = importlib.util.spec_from_file_location('config_local', path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return getattr(mod, name, None)
    return None


PRINTER = _local('PRINTER') or os.environ.get('FPVTANK_PRINTER')
# The robot's Pi over ssh, as user@address, for builds/twin/wifi_test.py. Not committed either: PI_SSH in config_local.py,
# or FPVTANK_PI_SSH. None when neither is set.
PI_SSH = _local('PI_SSH') or os.environ.get('FPVTANK_PI_SSH')


def zach(name):
    """path of one of Zach's parts: 'ball_plus', 'ball_minus' or 'post'"""
    return os.path.join(FUSION, ZACH[name])


def out(*parts):
    """a path under builds/head-v2/out/, creating the folder"""
    p = os.path.join(OUT, *parts)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


if not os.path.isfile(os.path.join(GEN, 'tree_parts_b.py')):
    raise SystemExit('tools/config.py: no generator at %s' % GEN)
# tools/ first, then the generator, then fixes/, ahead of whatever the script had put on sys.path. Moved to the front
# even when already there: sim/gauges/ and tools/ both have an export.py, and fixes/ and sim/gauges/ both have a snap.py, so
# the order decides which one a script gets. Before 2026-11-15 the order hung on how the script had spelled tools/.
for _p in (FIXES, GEN, TOOLS):
    while _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
