"""Slice for cost comparisons only. Never retain or send printer instructions."""

from pathlib import Path
import argparse, hashlib, json, re, subprocess, tempfile


def slice_part(stl, settings):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "estimate.gcode"
        subprocess.run(
            [
                "prusa-slicer",
                "--load",
                str(settings),
                "--export-gcode",
                "--output",
                str(path),
                str(stl),
            ],
            stdout=subprocess.DEVNULL,
            check=True,
        )
        lines = path.read_text(errors="replace")
        grams = float(re.search(r"filament used \[g\] = ([\d.]+)", lines)[1])
        duration = re.search(r"estimated printing time \(normal mode\) = (.+)", lines)[
            1
        ]
        seconds = sum(
            int(n) * {"d": 86400, "h": 3600, "m": 60, "s": 1}[unit]
            for n, unit in re.findall(r"(\d+)([dhms])", duration)
        )
        if not grams or not seconds:
            raise ValueError(stl.name)
        return dict(
            g=grams, seconds=seconds, mesh=hashlib.sha256(stl.read_bytes()).hexdigest()
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--models", type=Path, default=Path(__file__).parent)
    parser.add_argument("--parts", nargs="*")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a fresh output")
    settings = Path(__file__).with_name("pla.ini")
    reference = json.loads((args.models / "slicing.json").read_text())
    from incremental import encode

    fragments = args.output.parent / "slices"
    fragments.mkdir(exist_ok=True)
    results = {}
    for part, old in reference.items():
        if args.parts is not None and part not in args.parts:
            results[part] = old
            continue
        data = slice_part(args.models / "solids" / (part + ".stl"), settings)
        results[part] = dict(copies=old["copies"], **data)
        if data["g"] != old["g"] or data["seconds"] != old["seconds"]:
            print(
                part, data["g"] - old["g"], data["seconds"] - old["seconds"], flush=True
            )
    for part, result in results.items():
        fragment = fragments / f"{part}.json"
        fragment.write_bytes(encode(result))
    combined = {
        part: json.loads((fragments / f"{part}.json").read_text()) for part in reference
    }
    args.output.write_text(json.dumps(combined, indent=2) + "\n")
