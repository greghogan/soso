# /// script
# requires-python = "==3.12.*"
# dependencies = ["cadquery==2.6.1", "trimesh==5.2.4", "scipy==1.16.3", "pillow==13.0.0"]
# ///
"""Rebuild workshop candidates in a new directory, leaving reviewed models intact."""

import argparse, json, shutil, subprocess, sys
from pathlib import Path
from importlib.metadata import version
import trimesh
from comparison import circular_features, compare
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent


def profile_view(mesh, file, circles):
    # Orthographic projection of the whole mesh. Label overall spans only.
    image = Image.new("RGB", (1400, 850), "white")
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=26)
    x, y, z = mesh.extents
    scale = min(960 / x, 490 / y, 200 / z)
    left = 140
    for axis, top in [(1, 76), (2, 610)]:
        span = mesh.extents[axis]
        for face in mesh.triangles:
            pts = [
                (
                    left + (v[0] - mesh.bounds[0, 0]) * scale,
                    top + (mesh.bounds[1, axis] - v[axis]) * scale,
                )
                for v in face
            ]
            draw.polygon(pts, fill="#33727e")
        draw.text(
            (1150, top),
            f"{'Depth' if axis == 1 else 'Height'} {span:g} mm",
            fill="#15333f",
            font=font,
        )
        draw.line([(1120, top), (1120, top + scale * span)], fill="black", width=2)
    draw.line([(left, 57), (left + scale * x, 57)], fill="black", width=2)
    draw.text(
        (left, 12),
        f"{file.stem}     Overall width {x:g} mm     Plan and front silhouettes",
        fill="#15333f",
        font=font,
    )
    ink = "#15333f"

    def dimension(a, b, vertical):
        draw.line([a, b], fill=ink, width=2)
        for x0, y0 in (a, b):
            u, v = (10, 0) if vertical else (0, 10)
            draw.line([(x0 - u, y0 - v), (x0 + u, y0 + v)], fill=ink, width=3)

    dimension((left, 57), (left + scale * x, 57), False)
    for axis, top in [(1, 76), (2, 610)]:
        end = top + scale * mesh.extents[axis]
        dimension((1120, top), (1120, end), True)
        for pos in (top, end):
            draw.line([(left + scale * x, pos), (1120, pos)], fill="#7a979e")
    small = ImageFont.load_default(size=17)
    if circles:
        draw.text((1140, 128), "D and center (x, y) in mm", fill=ink, font=small)
    for n, (cx, cy, diam) in enumerate(circles[:12], 1):
        px = left + (cx - mesh.bounds[0, 0]) * scale
        py = 76 + (mesh.bounds[1, 1] - cy) * scale
        r = scale * diam / 2
        draw.ellipse((px - r, py - r, px + r, py + r), outline="#de842e", width=2)
        draw.line([(px - 6, py), (px + 6, py)], fill="#de842e", width=2)
        draw.line([(px, py - 6), (px, py + 6)], fill="#de842e", width=2)
        draw.text(
            (1140, 132 + 30 * n), f"D {diam:g}  ({cx:g}, {cy:g})", fill=ink, font=small
        )
    image.save(file)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--slice", action="store_true")
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    dest = args.output.resolve()
    if dest.is_relative_to(ROOT) or dest.exists():
        parser.error("Choose a new folder outside the source workshop.")
    shutil.copytree(
        ROOT, dest, ignore=shutil.ignore_patterns("__pycache__", "verified.json")
    )
    from incremental import graph, pending, tools

    jobs = pending(ROOT, args.full)
    (dest / "jobs.json").write_text(json.dumps(jobs, indent=2))

    def selected(kind):
        return [key.split("/", 1)[1] for key in jobs if key.startswith(kind + "/")]

    for script, names in (
        ("generate.py", [k for k in jobs if "/" not in k and k != "fits"]),
        ("assemblies/fit.py", ["fits"] if "fits" in jobs else []),
        ("assemblies/expand.py", selected("assembly")),
        ("preview.py", selected("preview")),
    ):
        if names:
            subprocess.run(
                [sys.executable, "-O", str(dest / script), *names], check=True
            )
    from incremental import ReviewJobs, digest
    import re

    jobs_review = ReviewJobs(dest, None if args.full else args.previous)
    (dest / "dimensions").mkdir()
    features = {}
    identical = []

    def payload(p):
        raw = p.read_bytes()
        if p.suffix == ".step":
            return re.sub(
                rb"'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d'",
                b"'timestamp'",
                raw,
                count=1,
            )
        return raw

    identity = {}
    for sub in ("solids", "assemblies", "previews"):
        for p in sorted((dest / sub).glob("*")):
            if p.suffix not in {".step", ".stl", ".png"}:
                continue
            base = ROOT / p.relative_to(dest)
            if not base.is_file():
                continue
            if digest(p) != digest(base):
                same = payload(p) == payload(base)
                if p.suffix == ".png":
                    with Image.open(p) as a, Image.open(base) as b:
                        same = (
                            a.size == b.size
                            and a.convert("RGBA").tobytes()
                            == b.convert("RGBA").tobytes()
                        )
                if same:
                    identical.append(str(p.relative_to(dest)))
                    shutil.copyfile(base, p)
            if p.suffix != ".png":
                identity[str(p.relative_to(dest))] = [digest(base), digest(p)]
    if identical:
        for name in ("solids/inventory.json", "assemblies/checksums.json"):
            data = json.loads((dest / name).read_text())
            for path in map(Path, identical):
                if name.startswith("solids/") and path.parent.name == "solids":
                    data[path.stem]["sha256"][path.suffix[1:]] = digest(dest / path)
                if name.startswith("assemblies/") and path.name in data:
                    data[path.name] = digest(dest / path)
            (dest / name).write_text(json.dumps(data, indent=2) + "\n")
    (dest / "metadata-only.json").write_text(json.dumps(identical))
    helpers = [
        digest(ROOT / name)
        for name in ("comparison.py", "mesh_policy.py", "rebuild.py")
    ]
    for path in sorted((dest / "solids").glob("*.stl")):
        step = path.with_suffix(".step")
        part = path.stem
        name = f"dimensions/{part}.json"
        png = f"dimensions/{part}.png"
        jobs_review.run(
            "features/" + part,
            [helpers, digest(step)],
            [name],
            lambda: (dest / name).write_text(json.dumps(circular_features(step))),
        )
        features[part] = json.loads((dest / name).read_text())
        jobs_review.run(
            "dimension/" + part,
            [helpers, digest(path), features[part]],
            [png],
            lambda: profile_view(trimesh.load_mesh(path), dest / png, features[part]),
        )
    (dest / "dimensions/circles.json").write_text(
        json.dumps(dict(schema=1, xy_diameter_mm=features), indent=2)
    )
    jobs_review.run(
        "geometry", [helpers, identity], ["geometry.json"], lambda: compare(ROOT, dest)
    )
    jobs_review.save()
    if args.slice:
        subprocess.run(
            [
                sys.executable,
                str(dest / "slice.py"),
                str(dest / "estimates.json"),
                "--parts",
                *selected("slice"),
            ],
            check=True,
        )
        (dest / "estimates.json").replace(dest / "slicing.json")
        (dest / "product-keys.json").write_text(
            json.dumps(graph(dest), indent=2) + "\n"
        )
    else:
        (dest / "slicing.json").rename(dest / "baseline-estimates.json")
    (dest / "versions.json").write_text(
        json.dumps(
            {
                "schema": 1,
                "toolchain": tools(),
                "packages": {
                    k: version(k)
                    for k in ("cadquery", "cadquery-ocp", "trimesh", "scipy", "pillow")
                },
            },
            indent=2,
        )
    )
