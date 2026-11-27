# Predictions: insert plate (`builds/twin/insert_plate.py`, 2026-11-22)

Written before the start. One plate, 20 min, 8 g, 4 walls: six insert wells 4.0-5.1 (5.5 deep, 3.4 pilot through) and a 2.6 tab
with the floor's 5.1 hole for a nut. His M3*4*5 inserts set with a soldering iron at about 220 C. Torque: an M3 x 10 tightened hard
with the hex key and backed out. Pull: the luggage scale under the head, straight up, to its top or until it lets go.

| # | Observable | Expected | Confidence | Rests on |
|---|---|---|---|---|
| 1 | Which wells need the heat | 4.0-4.6 sit on the mouth and need the iron; 4.8 is a light push; 5.1 drops in | 70 % | a 5 mm knurl; his 5.1 "slightly too large" |
| 2 | Torque: the insert turns | 5.1 turns; 4.8 may; 4.0-4.6 hold | 65 % | the usual hole for a 5 mm insert is about 4.0-4.4 |
| 3 | The best hole | 4.2 or 4.4: flush, square, holds the torque | 55 % | the same |
| 4 | Pull on the best insert | holds past 10 kg; the plastic round it lets go before the brass threads | 60 % | inserts in PLA are published at several hundred newtons pull-out |
| 5 | Pull on the nut tab | the nut pulls into the 5.1 hole, cracking the tab, before the insert lets go | 55 % | the nut's flats cover only 0.2 of tab past the 5.1 hole (pack_through's kill list) |

## Scored 2026-11-22 (Zach on the bench)

Zach: "None of the holes took it without heat. Ive tried the first three and all three were breakable by my hand. I havent yet tried
the last two but is it nessesary? nut was better for the frist three i tried. Lets stick with that". "The first three" read as 4.0,
4.2 and 4.4, left to right as engraved (not confirmed). Not tried: the bigger holes, which leave less plastic to grip, so they can
only do worse.

| # | Result |
|---|---|
| 1 | **fail**: every well needed the heat, 4.8 and 5.1 too |
| 2 | **fail**: the three he tried broke loose by hand ("breakable by my hand"); torque and pull not told apart |
| 3 | **fail**: no hole held |
| 4 | **fail**: the inserts let go by hand, far under 10 kg |
| 5 | **fail**: "nut was better" |

Also found: his inserts don't hold in PLA at any of these holes; the boxes stay on nuts.

**Reopened 2026-11-24 (Zach):** "the inserts were made with a hot glue gun. that effected it, need to test with soldering iron". The
plan above set them with a soldering iron at about 220 C; a glue gun's nozzle doesn't hold the insert square or reach that heat, so the
scores above test the glue gun, not the inserts or the holes. The verdict "inserts don't hold in PLA" is withdrawn until an iron test.

## Iron test on the old plate (written 2026-11-24, before he tries it)

Zach: "Use the old plate". The untried wells are 4.6, 4.8 and 5.1. Iron at about 220 C, the insert sinks under the iron's weight, pressed
flush with something flat. Same torque and pull as above.

| # | Observable | Expected | Confidence | Rests on |
|---|---|---|---|---|
| 6 | 4.6 with the iron | sinks square and holds the M3 x 10 tightened hard; harder to pull than the glue-gun ones | 55 % | the usual hole for a 5 mm knurl is about 4.0-4.4: 4.6 still gives 0.2 a side of melt to grip |
| 7 | 4.8 with the iron | sinks, but turns under hard torque | 55 % | 0.1 a side of melt is little for the knurl to bite |
| 8 | 5.1 with the iron | turns or pulls out by hand, as with the glue gun | 70 % | it nearly drops in cold |
| 9 | Against the nut | the nut is still the stronger, unless 4.6 holds | 60 % | a fail at 4.6+ doesn't rule out 4.0-4.4: those need a fresh plate |

**Not tried, parked (2026-11-27).** Zach: "don't want to do the soldering, the insert thing right now. I'd rather just screw them in."
The boxes stay on screws into plastic and nuts. #6-9 stand unscored.
