"""Straight trough for the companion joint saddle. Print two. Dimensions in mm."""
import cadquery as cq
from workshop_geometry import plate

LENGTH = 70.0               # The +X end sits at the butt joint
CLEAR_WIDTH = 22.0          # 3 mm per side for a centered 16 mm sphere
WALL = 2.0
WALL_HEIGHT = 18.0          # Above the rolling surface
FLOOR = 2.0
FLANGE = 8.0                # Foot outside each wall
PIN_FROM_END = 20.0         # Match the companion saddle
PIN_DIAMETER = 4.0
PIN_CLEARANCE = 0.40        # Per side, radial
SLOT_EXTRA = 0.6            # Total extra motion along the track
BED_RELIEF = 0.30

outer = CLEAR_WIDTH + 2 * WALL
foot_width = outer + 2 * FLANGE
pitch_y = (outer + FLANGE) / 2
slot_width = PIN_DIAMETER + 2 * PIN_CLEARANCE
slot_length = slot_width + SLOT_EXTRA
assert FLANGE >= slot_width + 2.4
assert slot_length / 2 < PIN_FROM_END < LENGTH - slot_length / 2
assert 0 < BED_RELIEF < FLOOR

part = (plate(LENGTH, foot_width, FLOOR)
        .edges("<Z").chamfer(BED_RELIEF))
for sign in (-1, 1):
    wall_y = sign * (CLEAR_WIDTH + WALL) / 2
    wall = (cq.Workplane("XY", origin=(0, wall_y, FLOOR))
            .box(LENGTH, WALL, WALL_HEIGHT, centered=(True, True, False)))
    part = part.union(wall)

# Slots stay outside the ball path. Either coupon can be turned end for end
# to bring its slotted end toward the center of the paired fixture.
slots = (cq.Workplane("XY", origin=(LENGTH / 2 - PIN_FROM_END, 0, -1))
         .pushPoints([(0, pitch_y), (0, -pitch_y)])
         .slot2D(slot_length, slot_width).extrude(FLOOR + 2))
part = part.cut(slots)

part = part.solids()
