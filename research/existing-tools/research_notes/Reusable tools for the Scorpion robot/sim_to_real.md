# Sim-to-real methods and reusable assets for a small skid-steer robot (Scorpion)

Notes gathered 2026-11-21. Scope: MuJoCo first, Isaac Sim/Lab second. Every claim has a source; anything unsourced is under Inferences or Gaps.

## 1. System identification tools and cheap bench tests (friction, motor torque-speed, servo response)

### Takeaway
MuJoCo now ships its own system identification toolbox (`mujoco.sysid`, since 3.5.0, Feb 2026; documented in 4.0.0, Nov 2026). It fits friction, damping, mass/inertia and actuator gains to recorded time series with a CPU, thread-parallel Gauss-Newton loop, and writes an HTML report. That is the most direct, CPU-friendly way to turn bench logs into model numbers. Isaac Sim's SysID extension does the same job with more optimizers, but it brings Isaac Sim with it.

### Cited Findings
- **`mujoco.sysid` (official).** Added in MuJoCo 3.5.0, released 2026-02-12: "Added a new System Identification toolbox (Python)", with a README and a Colab notebook — [MuJoCo 3.5.0 changelog](https://mujoco.readthedocs.io/en/3.5.0/_sources/changelog.rst.txt)
- 4.0.0 (2026-11-06) added a "Model tuning guide" and module documentation for `mujoco.sysid`. 4.0.1 came out 2026-11-11 — [MuJoCo changelog (latest)](https://mujoco.readthedocs.io/en/latest/changelog.html)
- **What it fits.** The README says it aims to "find parameters that make simulation match reality", using nonlinear least squares with box constraints. Its examples fit contact-pair sliding friction (`spec.pair("cp").friction[0]`), joint damping, body mass and CoM (`body_inertia_param`, `InertiaType.Mass`/`MassIpos`), full 10-D inertia (pseudo-inertia Cholesky), and actuator P/D gains (`apply_pdgain`). Sensor delay, gain and bias parameters exist, but their API is "not yet final". Any `MjSpec` property can be set through a callback — [mujoco sysid README](https://github.com/google-deepmind/mujoco/tree/main/python/mujoco/sysid)
- **How it fits.** Measured series go in through `TimeSeries.from_names`, controls through `TimeSeries.from_control_names`, and both are bundled as `ModelSequences` (several can be fitted jointly). The optimizer is Gauss-Newton with finite-difference Jacobians. Each perturbation is one rollout, and all of them run in one batched `mujoco.rollout` call, "parallelized across threads". `default_report` writes an interactive HTML report with videos, measurement overlays, parameter tables and confidence intervals — [mujoco sysid README](https://github.com/google-deepmind/mujoco/tree/main/python/mujoco/sysid)
- **Community `mujoco-sysid` (lvjonok / based-robotics, PyPI).** Parameter getters and setters for MuJoCo and MJX models, plus energy- and dynamics-based regressors (`mj_bodyRegressor`, `mj_jointRegressor`) in the Levenberg-Marquardt style. Its docs are listed as "to be generated" — [PyPI mujoco-sysid](https://pypi.org/project/mujoco-sysid/0.2.0); [GitHub](https://www.github.com/lvjonok/mujoco-sysid)
- **Isaac Sim System Identification extension** (page updated 2026-10-14; images reference extension 1.3.0 and Isaac Sim 6.0). It replays recorded commands, compares them with telemetry and adjusts parameters. It fits joint friction, stiffness, damping, armature, integral gain, actuator command delay, mass/CoM/inertia and joint-limit scales. Inputs are CSV, ROS 2 bag, MCAP or LeRobot. Optimizers are Levenberg-Marquardt, CMA-ES, Bayesian and Adam. A standalone "Newton MuJoCo" rollout path runs headless without PhysX, but it has no contact-force residuals. CUDA graph capture is used when it's available — [Isaac Sim SysID docs](https://docs.isaacsim.omniverse.nvidia.com/latest/robot_setup/ext_isaacsim_robot_setup_sysid.html)
- **Differentiable sysid in MuJoCo-XLA** (IROS 2025, a bipedal robot). Mass and inertia are identified from position, velocity and control logs, with no torque sensing, and friction is approximated by a neural net. The abstract claims "significantly improves trajectory following" but gives no number on the abstract page — [arXiv 2508.04696](https://arxiv.org/abs/2508.04696)
- **Cheapest friction test that worked in a published wheeled sim-to-real.** Wheeled Lab measured tyre friction of about 0.4 with a spring scale (under 5 USD) and centred its randomization range on it. A wide guessed range (0.2-0.8) gave "poor and inconsistent" policies — [Wheeled Lab, arXiv 2502.07380](https://arxiv.org/html/2502.07380v2)
- **Separating motor friction terms on the bench.** The MuJoCo DC motor note says the no-load current gives one equation, K·i0 = c + B·ω0, in two unknowns (Coulomb c, viscous B). You need friction measurements at several speeds to split them, and in MuJoCo terms c maps to `frictionloss` and B to `damping` — [MuJoCo DC Motor Model PDF](https://mujoco.readthedocs.io/en/latest/_static/dcmotor.pdf)

### Inferences
- For the Scorpion, `mujoco.sysid` fits the house rules: CPU-only rollouts (no GPU crash risk), works on the existing MJCF, and the HTML report doubles as the "one real reading on each gauge" record. Isaac Sim is overkill for a single desktop and adds a GPU dependency.
- Each sim piece has a cheap bench test that pins it:
  - **Tyre/track-ground friction.** Pull the robot with a luggage or spring scale on each real surface: static and kinetic, along the robot and across it. Lateral friction drives skid-steer turning.
  - **Gearmotor torque-speed.** Log no-load speed and current at two or three voltages. Read stall current with the wheel locked, briefly. Run a rope-and-weight lift (a known mass on a drum) to get torque at speed. That gives R, K, c and B for `dcmotor`.
  - **Servo response.** Command steps and ramps to the MG90S tail servo with a phone filming a marked horn at 120-240 fps, or an IMU on the horn. Fit delay, speed limit and deadband.
- Each fit should be validated on a held-out motion (Isaac's Franka tutorial uses separate training and validation motions; see Gaps), which matches the repo's negative-control rule.

### Gaps
- The `mujoco.sysid` README states no license (MuJoCo itself is Apache-2.0, but this was not verified for the sysid folder) and gives no examples for wheeled or contact-rich robots. Whether it can fit contact parameters like `solref`/`solimp` or condim-6 rolling friction wasn't confirmed beyond sliding friction via a callback.
- The official 4.0 "Model tuning guide" page itself wasn't fetched. Only the changelog line was.
- The Isaac Sim Franka tutorial's separate training/validation detail comes only from a search snippet; it wasn't fetched.

## 2. Open models of hobby servos and brushed gearmotors; skid-steer and tracked models with validation

### Takeaway
MuJoCo now has a first-class `dcmotor` actuator: back-EMF, resistance, current limit, optional inductance and thermal state, friction terms, and backlash via a documented two-joint trick. It can model the JGB37-520 directly from a few bench numbers. No validated open model of the MG90S or SG90 turned up. The closest reusable method is Rhoban's BAM (an Apache-2.0 servo friction identification tool with MuJoCo integration, built around a pendulum bench), plus MuJoCo's own position actuator with `timeconst` and actuator delay buffers. No tracked-vehicle model exists in MuJoCo: an April 2026 feature request is open with no maintainer reply.

### Cited Findings
- **MuJoCo `dcmotor` actuator.** A DeepMind write-up describes the model: voltage balance v = iR + Kω, torque τ = K·i, current saturation (clip to ±K·i_max) and optional winding inductance (current becomes a state; the quasi-static case holds when L/R is much less than the timestep). Coulomb friction maps to `frictionloss` and viscous drag to `damping`. Reflected inertia is Jr·N² and gearbox efficiency (70-90 %) is folded into an effective K. It also covers backlash ("supports backlash modeling via a dual-joint decomposition"), a lumped thermal model (R rising about 0.39 %/K for copper) and Stribeck/stick-slip micro-friction — [MuJoCo DC Motor Model PDF](https://mujoco.readthedocs.io/en/latest/_static/dcmotor.pdf)
- `dcmotor` is listed in the MJCF actuator reference — [XML Reference 3.11](https://mujoco.readthedocs.io/en/3.11.0/XMLreference.html). A third-party Unreal binding says it was introduced in MuJoCo 3.7.0 (secondhand) — [URLab dcmotor actuator](https://urlab-sim.github.io/UnrealRoboticsLab/api/components/actuators/umjdcmotoractuator/). 4.0.0 fixed dcmotor parameter handling ("allow zero motorconst for input="none", reject negative constants") — [MuJoCo changelog](https://mujoco.readthedocs.io/en/latest/changelog.html)
- **Servo-relevant MuJoCo features.** 3.1.6 (2024-06-03) added the position actuator's `timeconst`, which makes it stateful with `filterexact` dynamics (a first-order lag). 3.5.0 (2026-02-12) let "actuators and sensors now support arbitrary delays via history buffers". 3.1.0 added a PID actuator plugin — [MuJoCo 3.5.0 changelog](https://mujoco.readthedocs.io/en/3.5.0/_sources/changelog.rst.txt)
- **BAM, Better Actuator Models (Rhoban).** A library to "identify and use servo-actuator models in simulation engines". It uses a pendulum test bench, recorded under varying load and P-gain, then `python -m bam.fit` with model variants m1-m6. m1 is MuJoCo's default Coulomb-viscous model; the higher ones add Stribeck and load-dependent friction. Pre-identified models exist for Dynamixel XL320, XL330, MX64 and MX106 and two eRob units. It has APIs for MuJoCo CPU and mjlab/MuJoCo Warp. Apache-2.0 — [BAM docs](https://bam.readthedocs.io/en/latest/); [paper arXiv 2410.08650](https://arxiv.org/html/2410.08650v4)
- BAM was reused in a 2026 in-hand manipulation paper: one XC330 was identified on a single-servo pendulum bench with model m5, and the parameters were reused for all joints — [arXiv 2610.37652](https://arxiv.org/pdf/2610.37652)
- **SG90 measured response.** di Pasquo characterized the SG90's transient and steady-state response with an IMU on the shaft. The paper reports an input-to-motion delay attributed to the servo's internal sample rate, finds that a transfer function fitted to steps did not match ramps (so it fitted a second pair), and notes the behaviour is non-repeatable. This came from search snippets only; the numbers weren't extracted — [SG90 Servo Characterization (PDF)](https://d1yei2z3i6k35z.cloudfront.net/13060845/69335f08b550b_SG90ServoCharacterization.pdf); [Scribd copy](https://www.scribd.com/document/964040407/SG90-Characterization)
- **Datasheet values (not measurements).** SG90: stall torque 1.8 kgf·cm, 0.1 s/60°, dead band 10 µs at 4.8 V — [SG90 datasheet](https://tams.informatik.uni-hamburg.de/lehre/2023ss/vorlesung/es/doc/sg90.pdf). An MG90S datasheet lists a 5 µs deadband — [AZ-Delivery MG90S datasheet](https://cdn.shopify.com/s/files/1/1509/1638/files/MG90S_Micro_Servo_Datenblatt_AZ-Delivery_Vertriebs_GmbH.pdf). An embedded reference puts SG90/MG90S backlash at about 2-4° (unverified; from a search snippet) — [RC Servo Fundamentals](https://applied-ee.github.io/embedded/docs/motor-control/servo-position-control/rc-servo-fundamentals/)
- In a Dewesoft servo comparison, the WS-MG90S failed under load — [Dewesoft servo comparison](https://dewesoft.com/blog/servo-motor-comparison-accuracy-efficiency)
- **JGB37-520.** No independent measured data turned up; listings carry supplier figures only. For example, one 107 RPM variant lists 60 mA no-load, 3 kg·cm stall and 1.2 A stall current — [Seeed JGB37-520 listing](https://www.seeedstudio.com/Geared-Motor-ASLONG-JGB37-520-107RP-p-2167.html). Another listing states its values are supplier data, not independent tests — [rcdrone JGB37-520 encoder](https://rcdrone.top/products/jgb37-520-dc-gear-motor-with-encoder). Pololu publishes measured curves for its own 37D gearmotors, a similar class — [Pololu 37D datasheet](https://www.pololu.com/file/0J1706/pololu-37d-metal-gearmotors.pdf)
- **Tracks in MuJoCo.** Issue #3220 (opened 2026-04-14) asks for native tracked-vehicle support. It says MuJoCo "seems to lack a standard and robust way" to model tracks, and calls the workarounds crude (differential wheels), expensive (link chains) or hard to generalize (contact hacks). There is no maintainer reply and it is still open — [MuJoCo issue #3220](https://github.com/google-deepmind/mujoco/issues/3220)
- A 2017 paper notes that tracked-vehicle motion "is not available in most simulators" and that approximating models whose geometry doesn't match the real one can't reproduce real behaviour — [Fast Simulation of Vehicles with Non-deformable Tracks, arXiv 1703.04316](https://ar5iv.arxiv.org/html/1703.04316)
- **Skid-steer kinematic models with real data.** Rabiee and Biswas (ICRA 2019) give a friction-based kinematic model that predicts slip. It beat the extended differential-drive (ICR coefficient χ ≥ 1) and full linear models on more than 6 km of Clearpath Jackal trajectories on three terrains, and the dataset is public — [Rabiee & Biswas ICRA 2019](https://amrl.cs.umass.edu/papers/icra2019_skid_steer_kinematics.pdf)
- Mandow et al. give an experimental method for ICR estimation, applied to a Pioneer P3-AT — [Mandow et al.](https://core.ac.uk/download/194210373.pdf). A visual ICR estimator on a Jackal notes that ICR parameters can only be updated while turning — [arXiv 2006.04335](https://arxiv.org/pdf/2006.04335v4)

### Inferences
- The drive motors map straight onto `dcmotor`: four bench numbers (R from stall current at a known voltage, K from no-load speed, c and B from no-load current at two voltages), plus the gear ratio and the ESC's current limit. That replaces a guessed `motor`/`gear` torque. The RC ESC's throttle curve and brake/drag-brake behaviour are not covered by `dcmotor` and need their own step-throttle test.
- For the MG90S tail: a position actuator with `kp`, `timeconst`, `forcerange` (stall torque), a delay buffer and `frictionloss`, fitted with `mujoco.sysid` or BAM's pendulum method, is a reachable model. BAM's pendulum bench (a servo swinging a known mass on an arm) is cheap. Its library has no PWM hobby servos, so the MG90S would have to be identified, and it has no position feedback unless an IMU or video is added.
- A tracked Scorpion would be on unvalidated ground in MuJoCo. The wheeled version can be checked against the published skid-steer ICR coefficients and the Rabiee dataset method. The memory note that sim slip of 1.5-1.8 matches skid-steer data is that χ coefficient, and it can be measured on the real robot by commanding equal and opposite wheel speeds and filming the yaw rate.

### Gaps
- No open MuJoCo model of an MG90S or SG90 with measured validation was found. The di Pasquo numbers (delay, speed, fitted TF) weren't extracted; the PDF wasn't fetched in full.
- The exact `dcmotor` attribute names and defaults weren't read from the official XML reference (only the PDF and a secondhand binding page). The backlash "dual-joint decomposition" page wasn't fetched.
- No MuJoCo skid-steer model with published measured validation turned up.

## 3. Domain randomization practice and published sim-vs-real gaps (step, hill, self-righting, turning)

### Takeaway
Published quantitative sim-vs-real gaps for small ground robots on these specific tasks are scarce. Most papers report qualitative agreement ("resembled", "similar"). The practical lesson from the wheeled literature: measure friction and centre a narrow randomization range on it (wide guessed ranges hurt). Include static friction. Randomize actuator gains, narrowing them through repeated real-to-sim cycles.

### Cited Findings
- **Wheeled Lab** (Isaac Lab, RC-car class robots, MuSHR about 930 USD, one RTX 3080). Friction randomized around a measured 0.4. Actuator parameters came from spec sheets, and gains were randomized and narrowed over several "Sim2Real2Sim" cycles. There was no explicit ESC model; throttle was handled through randomized gains, and policies tend to "bang-bang", which makes throttle gain important. The paper reports no quantitative sim-vs-real gap metric, only task successes (for example visual policies 0/5 to 3/5) and qualitative issues: motor cogging, steering bias, noisy state estimates — [Wheeled Lab, arXiv 2502.07380](https://arxiv.org/html/2502.07380v2)
- **Static friction.** Conventional domain randomization usually leaves static friction out, and on a hexapod only adding it gave satisfactory real performance — [Impact of Static Friction on Sim2Real, arXiv 2503.01255](https://ar5iv.labs.arxiv.org/html/2503.01255)
- A wheeled-biped climbing paper randomizes friction over [0.2, 1.6] plus motor torque and Kp/Kd factors to cover simplified contact — [CTBC, arXiv 2509.02986](https://arxiv.org/pdf/2509.02986)
- A humanoid fall-recovery paper in MuJoCo found the simulator's simple friction model "seems to not adequately capture the real behavior" and lowered motor gains in both sim and robot — [FRASA, arXiv 2410.08655](https://arxiv.org/pdf/2410.08655)
- **Self-righting.** Johns Hopkins' Li lab built a cockroach-inspired self-righting robot in the Chrono engine and validated it against a physical robot qualitatively ("similar self-righting motion"). Adding randomness to wing-leg coordination raised righting probability near the failure boundary — [Li lab, simulation randomness facilitates self-righting](https://li.me.jhu.edu/simulation-randomness-facilitates-strenuous-self-righting/); [arXiv 2103.09450](https://arxiv.org/pdf/2103.09450v2). A simple energy-budget template model predicted righting outcome well relative to both simulation and experiment — [Li lab publications](https://li.me.jhu.edu/?p=7720)
- **Step climbing.** On a hybrid robot, a 2026 paper reported 8/10 successes on 6 cm steps and measured 275 W against a simulated 286 W (the hardware figure is total battery power) — [arXiv 2603.26687](https://arxiv.org/pdf/2603.26687). SWheg's Gazebo and real step tests agreed qualitatively — [arXiv 2210.15126](https://arxiv.org/pdf/2210.15126). OmniWheg measured climbing over eight heights (12-26 cm) with video tracking and torque logs — [arXiv 2203.02118](https://arxiv.org/pdf/2203.02118). A CPG wheel-leg robot's simulated 15 cm step "resembled" the real one, including the same veering case — [arXiv 2407.03765](https://arxiv.org/pdf/2407.03765). A 2006 study found that 4WD lets a small vehicle climb steps more than three times higher than 2WD — [IEEE 4142093](https://ieeexplore.ieee.org/document/4142093)
- **MuJoCo against motion capture.** A multi-legged robot's MuJoCo results "closely align" with real flat and rough terrain runs (qualitative) — [arXiv 2409.09473](https://arxiv.org/pdf/2409.09473)
- **Turning (skid-steer).** The ICR coefficient χ (1 means no slip) is terrain-dependent and fitted from real runs. The friction-based model improves both translational and rotational prediction error over it on the Jackal dataset — [Rabiee & Biswas ICRA 2019](https://amrl.cs.umass.edu/papers/icra2019_skid_steer_kinematics.pdf)

### Inferences
- The repo's T3 spread (50/90/150 mm on one step) is consistent with this literature: step and righting outcomes sit near cliffs where small parameter changes flip the result. The Li lab's randomness result supports reporting a success probability under randomization, not a single pass or fail.
- Randomization should come after the measurements in section 1. Centre ranges on measured friction and motor constants, then narrow with real readings, the Wheeled Lab cycle. That fits the repo rule "a search needs one real reading on each gauge it ranks by".

### Gaps
- No published quantitative sim-vs-real error was found for hill climbing, tow force or rough ground on small skid-steer robots. No MuJoCo-specific wheeled sim-to-real paper with gap numbers turned up.
- The Li lab's sim-vs-hardware agreement is mostly qualitative in the sources read.

## 4. Low-cost measurement tools to read real behaviour into the sim

### Takeaway
A phone at high frame rate plus either Tracker (free, GPL-3.0, autotracking and model overlay) or OpenCV ArUco markers gives millimetre-level planar position on the bench. ArUco's orientation is noisy, so yaw is better taken from an onboard IMU. A spring or luggage scale pins friction. These cover nearly every gauge without motion capture.

### Cited Findings
- **Tracker** (Open Source Physics). Free, open-source (GPL-3.0) video analysis and modelling. Its autotracker follows objects in 2D or along one axis, and it overlays simple dynamic particle models on the video for model-vs-real comparison. It needs the separate Xuggle video engine to open video files. Recent versions are 6.3.4/6.3.5 — [Tracker site](https://physlets.org/tracker/); [GitHub OpenSourcePhysics/tracker](https://www.github.com/OpenSourcePhysics/tracker); [ComPADRE entry](https://www.compadre.org/osp/items/detail.cfm?ID=7365)
- **ArUco accuracy.** Against a robot's forward kinematics, ArUco tracking had 5.73 ± 1.44 mm translation error but 29.75 ± 48.92° orientation error — [Markerless inside-out tracking, arXiv 1804.01708](https://arxiv.org/pdf/1804.01708)
- Botta and Quaglia (2020, *Machines*) built a low-cost indoor mobile-robot tracking system from a smartphone camera and an extended ArUco library, tested on static and moving targets. Their error numbers weren't extracted — [Machines 2020, 8, 29](https://iris.polito.it/retrieve/handle/11583/2831932/370896/machines-08-00029.pdf)
- ArUco marker maps from phone video (a Nexus 5) have been used as ground truth for trajectories — [Mapping and Localization from Planar Markers, arXiv 1606.00151](https://arxiv.org/pdf/1606.00151)
- An IMU on the shaft has been used to measure SG90 servo angle and response — [SG90 Servo Characterization](https://d1yei2z3i6k35z.cloudfront.net/13060845/69335f08b550b_SG90ServoCharacterization.pdf)
- A spring scale under 5 USD gave the friction coefficient used in a successful wheeled sim-to-real — [Wheeled Lab](https://arxiv.org/html/2502.07380v2)
- OmniWheg measured step climbing with video tracking plus motor torque logging — [arXiv 2203.02118](https://arxiv.org/pdf/2203.02118)

### Inferences
Gauge-to-tool mapping (each one a "named real test" per the repo's working rules):

| Gauge or sim piece | Cheap reading | Tool |
|---|---|---|
| Tyre/track friction (all gauges) | Static and kinetic pull force, along and across the robot, per surface | Spring or luggage scale |
| Drive motor (`dcmotor`) | No-load speed and current at 2-3 voltages; stall current; drum-and-weight lift | Multimeter or USB power meter, phone video of a marked wheel |
| Turning (G3) | Yaw rate and ICR coefficient for equal and opposite wheel commands | Overhead phone plus ArUco on the lid, or Tracker; IMU gyro for yaw |
| Step climb | Max height cleared on stacked boards (go/no-go ladder), pitch trace | Boards in 5-10 mm steps, side-view phone video, IMU pitch |
| Hill climb | Max slope before stall or slip, on a tilting board | Phone inclinometer on the board |
| Tow | Scale reading at stall or slip, on a measured surface | Luggage scale on a tether |
| Self-righting | Success rate over N tries, time to right, roll trace | IMU log, side video at 120-240 fps |
| Tail servo (MG90S) | Step and ramp response, delay, deadband | IMU or marker on horn, high-fps video |

- Logging the Pi 5's IMU in sync with commands gives exactly the `TimeSeries` (measurements plus controls) format `mujoco.sysid` takes.

### Gaps
- No direct benchmark was found of phone video plus OpenCV ArUco against an independent ground truth for a moving small robot. Botta and Quaglia's error figures weren't read.
- Specific Raspberry Pi 5 IMU logging tools and achievable rates weren't researched; no source.
- Markerless options (for example pose-from-video models) weren't researched.

## 5. Ranked shortlist: what it is, maturity, gauge mapping, and the bench test that shows it narrows the gap

### Takeaway
The cheapest gap-closer is MuJoCo-native: `dcmotor` for the drive, a position actuator with `timeconst` and delay for the servo, both fitted with `mujoco.sysid` on CPU to a few phone-video, IMU and scale readings. Each fit is accepted only if it also predicts a held-out gauge run.

### Cited Findings
- `mujoco.sysid`: official, in-tree since 3.5.0 (2026-02-12), documented in 4.0.0 (2026-11-06), CPU thread-parallel rollouts, HTML report — [README](https://github.com/google-deepmind/mujoco/tree/main/python/mujoco/sysid); [changelog](https://mujoco.readthedocs.io/en/latest/changelog.html)
- `dcmotor` actuator: official; per a secondhand source since about 3.7.0; parameter fix in 4.0.0 — [DC Motor PDF](https://mujoco.readthedocs.io/en/latest/_static/dcmotor.pdf); [URLab page](https://urlab-sim.github.io/UnrealRoboticsLab/api/components/actuators/umjdcmotoractuator/)
- BAM: Apache-2.0, peer-reviewed method (arXiv 2410.08650), MuJoCo CPU and Warp APIs, Dynamixel-centred library — [BAM docs](https://bam.readthedocs.io/en/latest/)
- Isaac Sim SysID extension 1.3.0 / Isaac Sim 6.0: more optimizers (CMA-ES, Bayesian), MCAP/ROS 2 inputs, uses CUDA graphs when available — [Isaac Sim SysID](https://docs.isaacsim.omniverse.nvidia.com/latest/robot_setup/ext_isaacsim_robot_setup_sysid.html)
- Wheeled Lab: open-source Isaac Lab wheeled sim-to-real ecosystem, trained on a single RTX 3080 — [Wheeled Lab](https://arxiv.org/html/2502.07380v2)
- Tracker: GPL-3.0, mature (6.3.x) — [Tracker](https://physlets.org/tracker/)
- Rabiee & Biswas skid-steer model and public Jackal dataset — [ICRA 2019](https://amrl.cs.umass.edu/papers/icra2019_skid_steer_kinematics.pdf)

### Inferences
Concrete tests that would show each tool narrows the gap. Each has a negative control: the same comparison run on the un-fitted model must show a larger error.
1. **Drive motor (`dcmotor` + sysid).** Fit on no-load and stall readings. Test it by predicting the speed of a drum-and-weight lift at a load not used in the fit. Pass: predicted speed within about 10 % and better than the current guessed actuator.
2. **Friction (scale) to the turn gauge.** Set the measured friction, then predict the yaw rate for an equal and opposite wheel command. Compare with overhead-video yaw rate. Pass: the error drops compared with the default friction.
3. **Tail servo (position actuator + `timeconst` + delay, or BAM).** Fit on steps, test on ramps (the SG90 paper found steps and ramps don't share one transfer function). Then predict one self-righting attempt's roll trace and compare with the IMU.
4. **Step gauge.** Real go/no-go ladder over 5-10 mm increments on the built robot against the fitted sim under randomization. Report the real max-height bracket and the sim's success probability at each height (the Li lab approach), with two seed sets per the repo rule.
- Park Isaac Sim/Lab, Genesis and PyBullet unless a policy-learning phase starts. For gauges on one robot, MuJoCo-native tools cover everything found, on CPU.

### Gaps
- Genesis and PyBullet sysid or wheeled sim-to-real tooling wasn't researched in this pass. No sources were gathered for them.
- MuJoCo Menagerie wasn't checked for small wheeled robots; the search turned up none.
