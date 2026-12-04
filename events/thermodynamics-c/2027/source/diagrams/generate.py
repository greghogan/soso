"""Generate C teaching diagrams alongside the shared Thermodynamics drawings."""
import argparse
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

B_GENERATOR = Path(__file__).resolve().parents[4] / "thermodynamics-b/2027/source/diagrams/generate.py"
spec = spec_from_file_location("shared_thermodynamics_diagrams", B_GENERATOR)
drawing = module_from_spec(spec)
spec.loader.exec_module(drawing)


def cycle(output):
    # Exact scales 88 SVG units/L and 1.38 units/kPa. Axes meet at the origin.
    # The vertical legs have zero width, hence no boundary work.
    body = """
<g fill="none">
  <path d="M81 47 V334 H565" stroke="#102d3d" stroke-width="2.5"/>
  <path d="M75 58 H257 M75 196 H257 M257 196 V340 M521 196 V340"
        stroke="#7c939e" stroke-width="1.7" stroke-dasharray="6 5"/>
</g>
<path d="M257 58 H521 V196 H257Z" fill="#cee9e8" stroke="#102d3d" stroke-width="3"/>
<path d="M257 58 H521" stroke="#006d70" stroke-width="5"/>
<path d="M521 196 H257" stroke="#a64910" stroke-width="5"/>
<path d="M376 47 L402 58 L376 69Z" fill="#006d70"/>
<path d="M402 185 L376 196 L402 207Z" fill="#a64910"/>
<path d="M248 139 L257 116 L266 139Z M512 116 L521 139 L530 116Z" fill="#102d3d"/>
<g font-size="20">
  <text x="8" y="27">Pressure (kPa)</text>
  <text x="65" y="65" text-anchor="end">200</text>
  <text x="65" y="203" text-anchor="end">100</text>
  <text x="67" y="341" text-anchor="end">0</text>
  <text x="257" y="365" text-anchor="middle">2.00</text>
  <text x="521" y="365" text-anchor="middle">5.00</text>
  <text x="389" y="365" text-anchor="middle">Volume (L)</text>
</g>
<g text-anchor="middle" font-weight="bold">
  <text x="389" y="30" font-size="21" fill="#006d70">Expansion +600 J</text>
  <text x="389" y="235" font-size="21" fill="#a64910">Compression −300 J</text>
  <text x="389" y="120" font-size="24">Net work +300 J</text>
  <text x="389" y="151" font-size="20" font-weight="normal">100 kPa × 3.00 L</text>
</g>
<path d="M110 126 H220 L240 126" stroke="#526874" stroke-width="1.8" fill="none"/>
<text x="100" y="113" font-size="18">Fixed volume</text>
<text x="100" y="155" font-size="19">0 J of work</text>
<text x="389" y="296" font-size="21" text-anchor="middle">1 kPa × 1 L = 1 J</text>"""
    for state, x, y, dx, dy in (("A", 257, 196, -22, 25), ("B", 257, 58, -22, -10),
                                 ("C", 521, 58, 22, -10), ("D", 521, 196, 22, 25)):
        body += f"""
<circle cx="{x}" cy="{y}" r="6.5" fill="#fff" stroke="#102d3d" stroke-width="3.5"/>
<text x="{x+dx}" y="{y+dy}" font-size="22" font-weight="bold" text-anchor="middle">{state}</text>"""
    drawing.save(output, "cycle-rectangle.svg", body, "Signed work of a rectangular pressure–volume cycle")


def entropy(output):
    # Matching bar baselines, both scaled to 100 SVG units per J/K.
    body = drawing.apparatus() + """
<rect x="14" y="12" width="572" height="155" rx="14" fill="#f2f7f8" stroke="#526874" stroke-dasharray="7 5" stroke-width="2"/>
<g text-anchor="middle" font-size="20">
  <text x="126" y="45">Hot reservoir</text>
  <text x="474" y="45">Cold reservoir</text>
  <text x="300" y="137">Insulated pair</text>
</g>
<g stroke-width="2.4" stroke-linejoin="round">
  <path d="M47 67 H205 V140 H47Z" stroke="#934818" fill="#ffe1ad"/>
  <path d="M395 67 H553 V140 H395Z" stroke="#006d70" fill="#c2e2e8"/>
</g>
<g text-anchor="middle" font-size="26" font-weight="bold">
  <text x="126" y="113" fill="#78350f">360 K</text>
  <text x="474" y="113">300 K</text>
  <text x="300" y="67">720 J</text>
</g>
<path d="M219 87 H354 V78 L381 92 L354 106 V97 H219Z" fill="#102d3d"/>
<text x="25" y="203" font-size="21" font-weight="bold">Entropy change</text>
<text x="569" y="203" font-size="18" text-anchor="end">Heat ÷ temperature</text>
<g font-size="19">
  <text x="26" y="246">Hot</text>
  <text x="26" y="293">Cold</text>
</g>
<rect x="100" y="221" width="200" height="32" fill="#ffe1ad" stroke="#934818" stroke-width="2"/>
<rect x="100" y="269" width="240" height="32" fill="#006d70"/>
<rect x="300" y="269" width="40" height="32" fill="url(#cut)" stroke="#006d70" stroke-width="2"/>
<path d="M300 254 V268" stroke="#526874" stroke-width="2" stroke-dasharray="4 3"/>
<g font-size="19" font-weight="bold" fill="#102d3d">
  <text x="117" y="244">−2.00 J/K</text>
  <text x="117" y="292" fill="#fff">+2.40 J/K</text>
</g>
<g font-size="19" text-anchor="end">
  <text x="569" y="244">−720 J ÷ 360 K</text>
  <text x="569" y="292">+720 J ÷ 300 K</text>
</g>
<path d="M300 310 V319 H340 V310 M320 319 V333" stroke="#102d3d" stroke-width="2" fill="none"/>
<text x="320" y="366" text-anchor="middle" font-size="24" font-weight="bold">Net gain of the pair = +0.40 J/K</text>"""
    drawing.save(output, "entropy-ledger.svg", body, "Entropy balance for two reservoirs exchanging 720 joules")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    output = parser.parse_args().output
    drawing.generate(output)
    cycle(output)
    entropy(output)
