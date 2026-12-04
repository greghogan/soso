"""Generate C teaching diagrams alongside the shared Thermodynamics drawings."""
import argparse
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

B_GENERATOR = Path(__file__).resolve().parents[4] / "thermodynamics-b/2027/source/diagrams/generate.py"
spec = spec_from_file_location("shared_thermodynamics_diagrams", B_GENERATOR)
drawing = module_from_spec(spec)
spec.loader.exec_module(drawing)


def cycle(output):
    labels = (
        drawing.label(82, 56, "Pressure (kPa)", 20)
        + drawing.label(310, 364, "Volume (L)", 20, "middle")
        + drawing.label(97, 137, "200", 20, "end")
        + drawing.label(97, 265, "100", 20, "end")
        + drawing.label(177, 332, "2.00", 20, "middle")
        + drawing.label(477, 332, "5.00", 20, "middle")
        + drawing.label(158, 285, "A", 20, "end")
        + drawing.label(158, 119, "B", 20, "end")
        + drawing.label(495, 119, "C", 20)
        + drawing.label(495, 285, "D", 20)
        + drawing.label(327, 183, "Work = 300 J per loop", 23, "middle")
        + drawing.label(327, 218, "(200 − 100) kPa × (5.00 − 2.00) L", 19, "middle")
        + drawing.label(327, 104, "Expansion", 19, "middle")
        + drawing.label(327, 288, "Compression", 19, "middle")
    )
    body = (
        '<path d="M110 67 V307 H548" stroke="#526874" stroke-width="3" fill="none"/>'
        '<path d="M110 130 H177 M110 258 H177 M177 258 V307 M477 258 V307" '
        'stroke="#7a8e98" stroke-width="2" stroke-dasharray="5 5" fill="none"/>'
        '<rect x="177" y="130" width="300" height="128" fill="#e3f1f3" stroke="#147d87" stroke-width="4"/>'
        + drawing.line(177, 224, 177, 177)
        + drawing.line(270, 130, 385, 130)
        + drawing.line(477, 162, 477, 222)
        + drawing.line(385, 258, 270, 258)
        + "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="#163c4a"/>'
                  for x, y in [(177, 130), (477, 130), (477, 258), (177, 258)])
        + labels
    )
    drawing.save(output, "cycle-rectangle.svg", body, "Signed work of a rectangular pressure–volume cycle")


def entropy(output):
    body = (
        drawing.cylinder(42, 116, 160, 89, "#f5d9bf", "#fcf0df")
        + drawing.cylinder(398, 116, 160, 89, "#c8e3ed", "#e4f1f6")
        + drawing.label(122, 75, "Hot reservoir", 24, "middle")
        + drawing.label(122, 168, "360 K", 27, "middle")
        + drawing.label(478, 75, "Cold reservoir", 24, "middle")
        + drawing.label(478, 168, "300 K", 27, "middle")
        + drawing.label(300, 137, "720 J", 23, "middle")
        + drawing.line(220, 162, 380, 162)
        + drawing.label(122, 253, "−2.00 J/K", 23, "middle")
        + drawing.label(478, 253, "+2.40 J/K", 23, "middle")
        + '<path d="M122 272 V298 H478 V272 M300 298 V323" stroke="#526874" stroke-width="2.5" fill="none"/>'
        + drawing.label(300, 354, "Total entropy change = +0.40 J/K", 24, "middle")
    )
    drawing.save(output, "entropy-ledger.svg", body, "Entropy balance for two reservoirs exchanging 720 joules")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    output = parser.parse_args().output
    drawing.generate(output)
    cycle(output)
    entropy(output)
