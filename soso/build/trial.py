"""Offline workshop comparisons and optional measured evidence, separate from reviewed CAD."""

from __future__ import annotations
import json, shutil, base64
from pathlib import Path
from html import escape
from .products import digest as key
from ..digests import digest
from ..site.workshop import estimates
from ..site.package_distributions import zipped


def prepare(base, dest, price, previous=None, *, sliced=True):
    """Material totals, review pages and one deterministic trial archive per plan."""
    prior = previous / "delivery.json" if previous else None
    old = json.loads(prior.read_text()) if prior and prior.is_file() else {}
    records = {}

    def produce(name, inputs, body):
        data = old.get(name, {})
        path = dest / name
        stamp = key([digest(Path(__file__)), inputs])
        reused = bool(
            previous
            and stamp == data.get("input")
            and (previous / name).is_file()
            and digest(previous / name) == data.get("sha256")
        )
        if reused:
            shutil.copyfile(previous / name, path)
        else:
            path.write_bytes(body())
        records[name] = dict(input=stamp, sha256=digest(path), reused=reused)

    lab = dest if sliced else base

    def material_data():
        report = estimates(lab, price)
        report["slicing"] = "candidate" if sliced else "approved baseline"
        return (json.dumps(report, indent=2) + "\n").encode()

    produce(
        "materials.json",
        [
            price,
            sliced,
            digest(Path(__file__).parents[1] / "site/workshop.py"),
            *[
                digest(lab / name)
                for name in ("plans.json", "bills.json", "slicing.json")
            ],
        ],
        material_data,
    )
    materials = json.loads((dest / "materials.json").read_text())
    geometry = json.loads((dest / "geometry.json").read_text())
    inventory = json.loads((dest / "solids/inventory.json").read_text())
    before = json.loads((base / "solids/inventory.json").read_text())

    def preview(p):
        return (
            '<img loading="lazy" alt="Part preview" src="data:image/png;base64,'
            + base64.b64encode(p.read_bytes()).decode()
            + '">'
        )

    parts = []
    for part, details in inventory.items():
        png = "previews/" + part + ".png"
        step = "solids/" + part + ".step"
        parts.append((part, png, step, details["size_mm"], before[part]["size_mm"]))

    def page():
        html = [
            "<!doctype html><meta charset=utf-8><title>Workshop trial</title><style>body{font:17px system-ui;max-width:66rem;margin:auto;padding:2rem;color:#153647}img{width:46%}article{border-top:1px solid;padding:1rem}pre{white-space:pre-wrap}</style><h1>Workshop trial</h1><p>Approved part on the left, candidate on the right. Dimensions in millimetres. Physical testing is separate.</p>",
            "<p>Geometry changes requiring review · "
            + escape(", ".join(geometry["changes"]) or "None")
            + "</p>",
        ]
        for plan, options in materials["plans"].items():
            html.append("<h2>" + escape(plan) + "</h2>")
            for method, v in options.items():
                quantities = ", ".join(
                    f"{k} × {q}" for k, q in v["printed_parts"].items()
                )
                html.append(
                    f"<p><strong>{escape(method.title())}</strong> · {v['g']} g · {v['seconds'] / 60:.1f} min printing · {escape(quantities)}</p><p>{escape(str(v['supplies']))}</p>"
                )
        for part, png, step, size, prior_size in parts:
            html.append(
                f"<article><h2>{escape(part)}</h2>"
                + preview(base / png)
                + preview(dest / png)
                + f'<p>{prior_size} → {size}</p><a href="dimensions/{part}.png">Dimension drawing</a><pre>'
                + escape(json.dumps(geometry["deltas"][step], indent=2))
                + "</pre></article>"
            )
        return "".join(html).encode()

    produce(
        "review.html",
        [
            parts,
            geometry,
            materials,
            [[digest(p / png) for p in (base, dest)] for _, png, *_ in parts],
        ],
        page,
    )
    (dest / "kits").mkdir(exist_ok=True)
    for plan in json.loads((dest / "plans.json").read_text()):
        slug = plan["id"]
        if Path(slug).name != slug:
            raise ValueError("Invalid kit name")
        files = {
            f"{folder}/{part}.{suffix}": dest / f"{folder}/{part}.{suffix}"
            for part in plan["parts"]
            for folder, suffix in (
                ("dimensions", "png"),
                ("solids", "step"),
                ("solids", "stl"),
            )
        }
        files["plan.json"] = json.dumps(
            dict(
                plan=plan,
                options=materials["plans"][slug],
                slicing=materials["slicing"],
            ),
            indent=2,
        ).encode()
        produce(
            "kits/" + slug + ".zip",
            [
                plan,
                materials["plans"][slug],
                materials["slicing"],
                digest(Path(__file__).parents[1] / "site/package_distributions.py"),
                {k: digest(v) for k, v in files.items() if isinstance(v, Path)},
            ],
            lambda: zipped(files),
        )
    (dest / "delivery.json").write_text(json.dumps(records, indent=2) + "\n")
    return records
