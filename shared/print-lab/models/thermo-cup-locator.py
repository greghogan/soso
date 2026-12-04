"""Loose, open-bottom cup locator for a cold fit trial. Millimetres."""
import cadquery as cq

CUP_OD = 57.0               # Largest cup diameter at PAD_HEIGHT.
RADIAL_GAP = 2.0
PAD_HEIGHT = 18.0
PAD_WIDTH = 12.0
ROUND = 1.5
RING_OD = 78.0              # Match thermo-throat-square.
RING_ID = 66.0
RING_HEIGHT = 2.0
OUTER_PAD_FACE = 37.0

inner = CUP_OD / 2 + RADIAL_GAP
assert 0 < inner < RING_ID / 2 < OUTER_PAD_FACE
assert OUTER_PAD_FACE**2 + (PAD_WIDTH / 2)**2 < (RING_OD / 2)**2
assert 0 < 2 * ROUND < min(PAD_WIDTH, OUTER_PAD_FACE - inner)
assert 0 < RING_HEIGHT < PAD_HEIGHT

part = cq.Workplane("XY").circle(RING_OD / 2).circle(RING_ID / 2).extrude(RING_HEIGHT)
pad = (cq.Workplane("XY").center((inner + OUTER_PAD_FACE) / 2, 0)
       .box(OUTER_PAD_FACE - inner, PAD_WIDTH, PAD_HEIGHT, centered=(True, True, False))
       .edges("|Z").fillet(ROUND).edges(">Z").fillet(0.8))
for angle in range(0, 360, 120):
    part = part.union(pad.rotate((0, 0, 0), (0, 0, 1), angle))
