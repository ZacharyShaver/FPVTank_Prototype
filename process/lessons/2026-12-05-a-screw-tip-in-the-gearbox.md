# A screw tip in the gearbox (2026-12-05)

**What happened.** The mule's gearmotors (JGB37-520) on the steel brackets were "either lose, or it wont turn". Zach blamed the
brackets and their orientation and was weighing new ones. The cause was the bracket's own M3 screws: snug, a tip reached a gear inside
the gearbox face. One screw on the rear-right stalled the motor; a quarter turn back (about 0.13 mm) gave full speed, with nothing in
between. Shorter screws on all four fixed it; the brackets stay.

**Why it was missed.** The face holes were measured once ("about 12 mm" into one hole, 2026-11-29) and the screw length was never
checked against them. A hole's depth isn't the depth of every hole on the face.

**The check that found it.** The encoders as a friction meter: every motor at one fixed pulse, counts a second per motor, the
untouched motors as controls (a sag on all of them is the pack; on one, that motor). Tighten one thing between bursts. A sudden stop
over a fraction of a turn is a tip touching; a gradual slowdown is a squeeze. It runs in seconds over ssh: reuse it when a drivetrain
feels stiff, before redesigning a part.

**How to apply.** Before a screw goes into a bought part's tapped hole, compare the screw's length under the head, less the plate, to
that hole's depth, hole by hole.
