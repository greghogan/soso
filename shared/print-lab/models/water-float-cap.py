"""Print exterior down, invert to fit the open float body. Units mm."""
import cadquery as cq

CAP_OD = 26.0
CAP_THICKNESS = 2.4
BODY_ID = 22.8
FIT_ALLOWANCE = 0.4        # Across diameter, before sealing.
SKIRT_WALL = 1.6
SKIRT_DEPTH = 4.0
STEM_OD = 7.0
BORE_EXTRA = 0.3
GUIDE_DEPTH = 4.0
BOSS_OD = 11.0

skirt = (BODY_ID - FIT_ALLOWANCE) / 2
bore = (STEM_OD + BORE_EXTRA) / 2
assert 0 < bore < BOSS_OD / 2 < skirt - SKIRT_WALL < skirt < CAP_OD / 2
top = cq.Workplane("XY", origin=(0, 0, CAP_THICKNESS))
part = (cq.Workplane("XY").circle(CAP_OD / 2).extrude(CAP_THICKNESS)
        .union(top.circle(skirt).circle(skirt - SKIRT_WALL).extrude(SKIRT_DEPTH))
        .union(top.circle(BOSS_OD / 2).extrude(GUIDE_DEPTH))
        .cut(cq.Workplane("XY").circle(bore).extrude(CAP_THICKNESS + GUIDE_DEPTH)))
