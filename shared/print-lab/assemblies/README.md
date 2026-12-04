# Two fits to inspect before printing

Open the multi-body STEP files in CAD. Hide a component or take a section through the joint. Keep units in millimeters. Use the individual STL files for slicing. The assembly files place parts in contact and include unsupported overhangs in this orientation.

## Roller Coaster B

Open **track-joint.step**. The two colors on the trough distinguish identical pieces. Rotate one coupon half a turn in the horizontal plane so both slotted ends meet at the gap in the side walls of the saddle. The saddle supports 40 mm on each side. The track floor sits 5.2 mm above the bottom of the saddle. Compare the 4 mm pegs with the 4.8 mm slots. Check the cooled pieces sit flush before testing the joint.

The script checks a centered 16 mm reference sphere at five points, including both sides of the seam. The sphere is a calculation aid and is omitted from the STEP. This test cannot establish motion or predict the delay in a full course.

## Engineering CAD C

Open **pin-fit.step**. The pin rests on the second hole from the clipped end. The 8.2 mm bore leaves 0.2 mm across the diameter of the 8 mm shaft and 0.1 mm on either side when centered. The shaft projects below the plate. Support the plate at the edges when trying the actual fit. The chosen hole illustrates clearance. It need not be the best fit on a particular printer. Preserve nominal drawing dimensions in the scored exercise.

## Repeating the check

With CadQuery 2.6.1, run `python fit.py` here to rebuild the assembled views from the individual STEP files. The program checks for solid overlap, repeats the geometric probes, reimports the exported files, and checks solid counts and volumes. Changing the supplied dimensions may require changing the corresponding placement or probe positions.

The checksums describe the packaged files. CAD exporters may reorder color records on a fresh export, so recheck geometry and component placement when comparing two builds.
