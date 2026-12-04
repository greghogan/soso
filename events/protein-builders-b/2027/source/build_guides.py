"""Build Protein Builders study and build editions and their local practice data."""

import json
from math import dist
import os
from pathlib import Path
import subprocess
import sys

source = Path(__file__).resolve().parent
root = source.parents[3]
sys.path.insert(0, str(root))
from shared.build_paths import event_output
from diagrams.generate import coordinates


def main():
    event = source.parent
    subprocess.run([sys.executable, str(root / "shared/build_thermo.py"), *sys.argv[1:]],
                   env={**os.environ, "SOSO_EVENT_DIR": str(event)}, check=True)
    data = json.loads((source / "practice-cases.json").read_text())
    atoms = coordinates()
    data["lysozyme"] = []
    for first, second, bonded in [(6,127,True),(30,115,True),(64,80,True),
                                   (76,94,True),(6,30,False),(80,94,False)]:
        data["lysozyme"].append({
            "positions":[first,second], "bond":bonded,
            "alpha":round(dist(atoms[first,"CA"],atoms[second,"CA"]),2),
            "sulfur":round(dist(atoms[first,"SG"],atoms[second,"SG"]),2),
        })
    runtime = event_output(event) / "web/interactives"
    (runtime / "fold-data.js").write_text("const foldPractice = " + json.dumps(data, ensure_ascii=False, indent=2) + ";\n")


if __name__=="__main__":
    main()
