"""Turn the practice Gauge Fixture pin upside down for support-free printing. mm."""
import cadquery as cq
from workshop_geometry import GAUGE_PIN, GAUGE_HEAD_HEIGHT

stem_diameter = GAUGE_PIN
stem_length = 20.0
head_diameter = 12.0
head_height = GAUGE_HEAD_HEIGHT
assert 0 < stem_diameter < head_diameter and min(stem_length,head_height) > 0
part = (cq.Workplane("XY").circle(head_diameter/2).extrude(head_height)
        .faces(">Z").workplane().circle(stem_diameter/2).extrude(stem_length))
