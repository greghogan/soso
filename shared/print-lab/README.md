# 3D printing for build practice

Use these workshop examples to test a particular fit or operation. Read the part note and try the hand-built option before committing a long print. The designs have been modeled and sliced. Physical fit, print time and event performance still need measurement.

## How little can you print?

Start with the conventional build and measure the problem. Each plan suggests one part to try if that problem persists. Reuse the part across trials and share gauges between teams. The print list is an inventory of options. Make a second copy only when the test requires two simultaneous contacts or a matched pair.

For example, start with a paper square and a folded card angle for Thermodynamics. If the angle drifts, print one triangular gauge, tape it down and move it from face to face. Keep it away from heat. For sorting, put folded bins and scrap supports under the window deck. For a viewing marker, fold a tent card.

The lighter tools still need fit and stiffness checks on your machine. Discard a warped gauge or one that flexes under normal use. Keep any load-bearing, moving or sealed component at its specified dimensions and re-test after any material change.

## From file to bench

1. Choose the part by its note. The pictures are views of the supplied geometry. The STEP file is a solid for CAD. The STL mesh uses millimeters. Check the bounding box in the inventory before slicing at 100%. Keep the flat base on the bed.
2. To adapt a dimension, copy the entire part folder, including the workshop_geometry folder when present, edit its named dimensions in millimeters and run it with CadQuery 2.6.1 in a Python 3.12 environment. Append the two lines below to export your own sizes. The Python files define a part without automatically writing anything. Check all mating dimensions again.
3. Start with one coupon or tool. Verify holes, levels and sliding faces after cooling. Reject rocking feet, interference and loose registration. Use the same reference piece when comparing with the hand method.
4. Log operator, date, design revision, printer, material, orientation, measured dimensions and repeat tests. Include failed prints, setup, finishing and hand fabrication time. Keep the print only if it solves a measured problem.

```python
import cadquery as cq
cq.exporters.export(part, "my-trial.step")
cq.exporters.export(part, "my-trial.stl", tolerance=0.025, angularTolerance=0.1)
```

## Interpreting the estimates

PrusaSlicer 2.9.2 ran each STL separately with a generic PLA profile, 0.4 mm nozzle, 0.20 mm first and subsequent layers, 1.75 mm filament at 1.24 g/cm³, three perimeters, four top and bottom layers, 20% rectilinear infill, 60 mm/s perimeters and 80 mm/s infill. Supports and skirts were off. Values are estimates per copy, excluding human work and retries. Machine acceleration, cooling and your slicer profile can change them. Use the material recommended for the part. For instance, re-slice the float in PETG. The PLA profile serves as a common planning baseline. Slice again for your printer.

## What to take to the event

These are practice examples. Leave the aids at home. A team choosing to develop a part that stays on its entry should make and explain its own design, check the event's materials and kit rules and check local instructions. Modeling a printed component counts as construction under the [national clarification](https://www.soinc.org/rules-and-code-ethics-science-olympiad-declares-one-or-more-15-member-team-must-have-constructed). See the [Building and Tools Policy](https://www.soinc.org/building-and-tools-policy). No supplied example establishes competition eligibility.

Science Olympiad Study Omnibrary · 2027. Original model geometry, previews and notes are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code uses [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0).

## Comparing three builds

Start with the conventional method as a control. Try the hybrid if a single fit or alignment limits repeatability. Reserve the print-intensive set for testing several interfaces together. For flight and other material-sensitive events the larger set consists of workshop tools. Keep the flight article or other restricted construction separate. Run the plan’s test on all three approaches under the same conditions and record the results in the bench log.

Open plans/ to find the comparison, hardware and test for each included event. Each plan lists its own example set. Other individual files are alternatives or separate practice tools. Machine estimates sum separate print jobs. Hands-on minutes are rough planning allowances after printing. Fitted STEP files and exploded views illustrate the named interface, sometimes just one of several repeated units. Source stock, fasteners and other unprinted hardware separately. Slice the individual STL files only.
