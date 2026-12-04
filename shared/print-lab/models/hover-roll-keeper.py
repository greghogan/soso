"""Light crossbar sized for the two tapped towers of the full-roll tray."""
import cadquery as cq

# mm. Align one round pivot and a short relief slot over the tray centers.
PITCH, WIDTH = 39.0, 10.0
THICK, BORE = 3.2, 3.6
RELIEF = 1.2            # total extra slot length to accommodate pitch variation
WINDOW, END_MARGIN = 4.0, 9.0
assert WIDTH > BORE + RELIEF + 4 and WIDTH > WINDOW + 4
assert PITCH > 2 * END_MARGIN + WINDOW
assert END_MARGIN > (BORE+RELIEF)/2 + 4

part = cq.Workplane("XY").slot2D(PITCH+WIDTH, WIDTH).extrude(THICK)
for x, length in ((-PITCH/2, 0), (PITCH/2, RELIEF), (0, PITCH-2*END_MARGIN)):
    cutter = cq.Workplane("XY").center(x, 0)
    if x == 0:
        cutter = cutter.slot2D(length, WINDOW)
    elif length:
        cutter = cutter.slot2D(BORE+length, BORE)
    else:
        cutter = cutter.circle(BORE/2)
    part = part.cut(cutter.extrude(THICK+1))
