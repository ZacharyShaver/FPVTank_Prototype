# A loft rang between its sections (2026-12-02)

**What happened.** The mule's body is a loft through 19 horizontal sections (`builds/twin/mule_body.py`). CadQuery's
`Solid.makeLoft(..., ruled=False)` passed through every section, said the outside was valid, and swung out between them:
its surface reached y 174 and x -52 where the sections stop at 74 and -2.5. The inside's loft came out invalid, and cutting
one from the other left 29 pieces. Nothing in the drawing looked wrong; the "one solid" check caught it, and only because the
first cut was so broken.

**Why.** OCC's ThruSections defaults to high-degree curves on evenly spaced parameters. Uneven gaps between sections (60 mm of
straight wall, then sections 1.5 apart round the top), and two sections 0.01 apart where two rounds met, made the curve
overshoot, the way a high-degree polynomial does through uneven points.

**The fix.** Build the loft with `BRepOffsetAPI_ThruSections` directly: `SetMaxDegree(2)`, `SetParType(Approx_Centripetal)`.
It keeps to the sections (off by 0.01). Sample the inside and the outside at the same heights and angles, so the wall stays an
offset (heights picked for each round separately thinned the wall to 0.13 under the top).

**The check.** `mule_body.extent()` reads a loft's real extents from a mesh (OCC's own bounding box is loose on a B-spline),
against the drawing's, with CadQuery's default loft as the control. Any new generator that lofts should check its extents.
