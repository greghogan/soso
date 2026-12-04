"""Stationary shouldered bushing. Invert over the arm after printing."""
import cadquery as cq

# mm. Set stem length from measured arm thickness, including surface finish.
ARM = 4.0
END_FLOAT = 0.6
STEM, BORE = 7.0, 3.5
FLANGE, RIM_HEIGHT = 14.0, 2.0
assert FLANGE > STEM + 4 and STEM >= BORE + 3
assert 0 < END_FLOAT < ARM / 4

part = (cq.Workplane("XY").circle(FLANGE/2).extrude(RIM_HEIGHT)
        .faces(">Z").workplane().circle(STEM/2).extrude(ARM+END_FLOAT))
part = part.cut(cq.Workplane("XY").circle(BORE/2).extrude(RIM_HEIGHT+ARM+END_FLOAT+1))
