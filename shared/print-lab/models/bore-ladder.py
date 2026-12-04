"""Gauge Fixture transfer exercise. Trial sizes only, never change the drawing. mm."""
import cadquery as cq
from workshop_geometry import GAUGE_PIN, GAUGE_PITCH, GAUGE_WIDTH, GAUGE_ALLOWANCES

pin_diameter = GAUGE_PIN
allowances = GAUGE_ALLOWANCES  # diametral, ordered from the chamfered end
pitch = GAUGE_PITCH
width = GAUGE_WIDTH
thickness = 5.0
length = pitch*len(allowances)
assert pin_diameter + max(allowances) < min(pitch, width)-3
profile = [(0,4),(4,0),(length,0),(length,width),(0,width)]
part = cq.Workplane("XY").polyline(profile).close().extrude(thickness)
for i, delta in enumerate(allowances):
    part = part.cut(cq.Workplane("XY").center((i+0.5)*pitch,width/2)
                    .circle((pin_diameter+delta)/2).extrude(thickness))
