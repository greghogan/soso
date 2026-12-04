"""Build the Engineering CAD guides and package the neutral practice files."""

import json
import os
from pathlib import Path
import sys

event = Path(os.environ.get("SOSO_EVENT_DIR", Path(__file__).resolve().parents[1]))
root = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(root))
from shared.build_paths import event_output, render_guides
from soso.assets.generated import resolve
from soso.site.package_distributions import zipped


def main():
    render_guides(event)
    runtime = event_output(event) / "web/interactives"
    assets = event / "assets/fixtures"
    answers = json.loads((assets / "answers.json").read_text())
    cases = {}
    starter_files = {}
    solutions = {"answers.json": (assets / "answers.json").read_bytes(),
                 "fixtures.py": (event / "source/diagrams/fixtures.py").read_bytes(),
                 "stations.json": (event / "source/diagrams/stations.json").read_bytes()}
    for name, case in answers.items():
        parts = case["parts"]
        cases[name] = {"parts": [[part["name"], part["volume_mm3"]] for part in parts[1:]],
                       "center": case["center_mm"]}
        starter = parts[0]["name"] + ".step"
        for part in [name, *(part["name"] for part in parts)]:
            relative = f"{name}/{part}.step"
            fixture = (assets / relative).relative_to(event.parents[2])
            solutions[relative] = resolve(event.parents[2], fixture).read_bytes()
        starter_files[starter] = solutions[f"{name}/{starter}"]
    for title, count in (("Index", 3), ("Bridge", 4)):
        schedule = json.loads((event / "source/diagrams/stations.json").read_text())[title]
        case = answers[title + " Fixture"]
        assert len(schedule["stations"]) == count and len(case["parts"]) == 1 + 2 * count
    attribution = (
        "Science Olympiad Study Omnibrary · Engineering CAD C, 2027\n"
        "CAD drawings and model data: CC BY 4.0. https://creativecommons.org/licenses/by/4.0/\n"
        "Editable Python source: Apache 2.0. https://www.apache.org/licenses/LICENSE-2.0\n"
    )
    starter_files["README.txt"] = (attribution +
        "Import the base for your selected case and verify the named base is one solid.\n"
        "Assign a custom density of 2700 kg/m^3. Fix its lower low-X low-Y corner at the world origin.\n").encode()
    solutions["README.txt"] = (attribution +
        "Individual STEP files use local part coordinates. Assembled files use global coordinates.\n"
        "Verify or assign the densities from answers.json after import. fixtures.py requires CadQuery.\n").encode()
    (runtime / "fixture-answers.js").write_text("const fixtureAnswers = " + json.dumps(cases, indent=2) + ";\n")
    (runtime / "practice-starters.zip").write_bytes(zipped(starter_files))
    (runtime / "practice-solutions.zip").write_bytes(zipped(solutions))


if __name__ == "__main__":
    main()
