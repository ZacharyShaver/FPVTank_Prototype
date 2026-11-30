# The mule floor: interfaces and pre-mortem (draft, 2026-11-29)

Written before the floor is drawn, while Zach measures the 330 motors. Zach asked what would let fewer faults escape; the answer
was to test each new load path before the whole part prints, and to pull the matching past failures before drawing
(`process/audit/2026-11-29-housekeeping.md`). The mule is mechanical again (motors, couplings, wheels, drops), the kind the
process is weakest on.

The past failures come from `python process/checks/premortem.py shaft driver screw-pla screw-metal post drop wire assembly align
heat`, read and kept where they apply. E rows are the first tank prototype's drivetrain (July-August); they had dropped out of view.

Loads are guesses until the bench reads them: the sim's motor, 1.0 N m stall at the wheel at 12 V, about 0.6 at 2S; the robot
about 2 kg (the cap), so about 5 N on each wheel standing, many times that landing from a drop.

| # | Joint | Load | Checked by | Past failures | Test before the full print |
|---|---|---|---|---|---|
| 1 | Gearbox face to its mount (bracket in B, printed pod in C): M3 into the gearbox's own threads, six on a 32 circle | the stall's reaction, about 0.6 N m; a drop through the wheel; vibration | geometry: hole pattern (his 32, caliper); **screw length against the face's thread depth (unmeasured: a long screw can reach the gears)** | P22 (screws "on hand" were nylon and bent), C11 (a pilot 0.6 off its screw passed nine checks) | one coupon plate screwed to a motor, run and stalled: no bind, no loosening |
| 2 | Mount to the floor: B, the bracket's base through the floor into nuts; C, a pod's flange on the floor's edge | a drop and a kick through the wheel; the stall's reaction | geometry: hole walls (K49), overhangs (K51), solid footing; **no load check** | L27 / C22 (a post snapped at the floor in one drop), L29 (PLA threads loosen with reuse: nuts), P14 (a screw that pulls across the layers snaps the seat), L26 (holes broke out at an edge), C26 (a geometry pass says nothing about torque) | **one pod (or bracket) on a floor strip with a motor and wheel**: stall it, pull the wheel sideways with the luggage scale, drop it from 30 cm with a weight on, kick it |
| 3 | Shaft to coupling: set screws on the D-flat (coupling 18 long, 12 across, his caliper) | drive torque, reversing shocks, landings | none (bought parts) | **E02 (a pinion slipped on the motor shaft: no grub screw)**, P16 (a gear slipped on a PLA spline), the spline that wore smooth in a week | screws on the flat, threadlocker; a paint mark across shaft and coupling; 5 min of hard reversals, then look at the mark |
| 4 | Coupling to wheel | the same torque, and side loads | none | none on record | **open: how the wheel holds the coupling (sheet question)** |
| 5 | The wheel hanging off the gearbox: its middle about 27.5 off the face (his about 14 to the wheel, plus half of 27) | the robot's weight and every landing, as bending on the output shaft and its bushing | none | none on record (new to the robot) | part of test 2's drop: spin the wheel after and look for wobble |
| 6 | Each tyre's swept circle (67-68, his caliper) against pods, brackets, floor and boxes | none: clearance | geometry: the mule fit's wheel clearance, **each wheel alone, with 1 mm of wobble, the gap probed, not just zero overlap** | P24 (wires into turning screw heads), C08 (stacked copies hid overlaps), the zero-overlap lesson | in the fit view, then the coupon |
| 7 | A hex key to every screw once assembled: the coupling's set screws with the wheel on, the mount screws under each motor | assembly | **geometry: a key-sized cylinder along each screw's axis, clear in assembly order** (not written yet) | the 09-18 driver-access lesson, P10 (no room to drive the gear's screws), P18 (the horn's screw couldn't reach) | with the coupon: can every screw be turned with the wheel on? |
| 8 | Assembly order: motors to mounts, mounts to the floor, wheels, boxes, leads | assembly | geometry: the slide-in sweep, part by part (seated isn't assembled) | P01, P21, C04, C24 | the coupon goes together in the floor's order |
| 9 | Four wheels lined up: axles parallel and level, the floor flat | none: drift and scrub | geometry (drawn so); the floor printed flat (L35: nothing lifted on the new plate) | **E01 (one side had no breakaway: a warped printed wheel)**, E03 (a wrong gear ratio fitted from the start), L24 (long flat parts lifted at the corners) | a straight run on a flat floor: measure the drift over 2 m (the sim's drift gauge) |
| 10 | Motor leads and encoder plugs to the ESCs (two motors a side in parallel) | strain at the plug in a drop; a tug in assembly | **geometry: leads and plugs modelled from the motor sheet (B, C), clear of every turning part** | **E04 (drove in circles: leads crossed at the ESC)**, L23 / C20 (leads not in the model), L36 / C31 (the plug's body), P19 (wires squashed in a lane), P24 | before mounting: each motor alone at + throttle turns its wheel forward; mark the leads |
| 11 | Encoder leads to the ESP32 | lengths set where boxes can sit | geometry: lead length (motor sheet C) against each box's place | E05 (a clone part behaved unlike its datasheet: measure at the wire), lead lengths set spacing (11-08) | count pulses per wheel turn on the ESP32 (listings say 11 or 20) |
| 12 | Packs to the ESCs | a pack drained flat | a power-up checklist, not geometry | **E06 (the ESC's battery jumper on NiMH drained two 2S packs to 2 V a cell)** | before first power: the jumper on LiPo, the alarm on the pack |
| 13 | Motor heat into a PLA mount (C's pods hold the can) | stall and hard driving warm the can; PLA softens at 55-60 C | none | L38 (heat found only when measured) | 30 s stalled, then 5 min of driving: the can's temperature (hand, or a thermometer) |
| 14 | The 2.6 floor carrying four motors at its ends | landings bend it; one wheel on a step twists it | none (the FEM is unvalidated) | L27 (a post off the floor), "a rigid root hides the joint" (10-29) | the whole mule dropped onto its wheels from 15 and 30 cm, as the gauge drops |

## What this adds to the measuring

- **The gearbox face's thread depth**: how far an M3 goes in before it stops. It sets the mount screws' length (row 1).
- How the wheel holds the coupling, and how the coupling grips the shaft: already on the wheel sheet (rows 3, 4).
- The motor's leads and plug (motor sheet B, C): rows 10 and 11.
- Whether the brackets came: rows 1 and 2 in B.

## What the floor's print waits on

Rows 2, 3, 5 and 13 are forces with no check that can read them. Their test is one coupon: a pod (or bracket) on a strip of floor,
one motor and one wheel, about the size of the 11-08 ring test. It prints and gets stalled, pulled, kicked, dropped, reversed and run
warm before the whole floor goes to the printer. Rows 7 and 10 want a check written once the floor is drawn (a key path; leads as
parts). Row 12 is a checklist line for the first power-up.
