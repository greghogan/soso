"""Removable washer centering tray before final fixation. Dimensions in mm."""
import cadquery as cq

BODY_ID = 22.8
FIT_ALLOWANCE = 0.4
WASHER_OD = 18.0           # Measure actual stainless washers.
WASHER_ID = 6.4
RIM_ALLOWANCE = 0.8
PIN_ALLOWANCE = 0.6
FLOOR = 1.2
RIM_HEIGHT = 3.0
PIN_HEIGHT = 7.0

outer = (BODY_ID - FIT_ALLOWANCE) / 2
well = (WASHER_OD + RIM_ALLOWANCE) / 2
pin = (WASHER_ID - PIN_ALLOWANCE) / 2
assert 0 < pin < well and outer - well >= 1.2
assert 0 < RIM_HEIGHT < PIN_HEIGHT
top = cq.Workplane("XY", origin=(0, 0, FLOOR))
part = (cq.Workplane("XY").circle(outer).extrude(FLOOR)
        .union(top.circle(outer).circle(well).extrude(RIM_HEIGHT))
        .union(top.circle(pin).extrude(PIN_HEIGHT).edges(">Z").chamfer(0.5)))
