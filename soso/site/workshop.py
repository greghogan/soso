"""Measure workshop inputs independently of CAD authoring dependencies."""

import json, hashlib


def measurements(root):
    data = json.loads((root / "slicing.json").read_text())
    inventory = json.loads((root / "solids/inventory.json").read_text())
    if data.keys() != inventory.keys():
        raise ValueError("Workshop parts and estimates differ")

    from ..assets.generated import resolve, workshop_paths

    lab = next(
        (
            p
            for p in (root, *root.parents)
            if p.name == "print-lab" and p.parent.name == "shared"
        ),
        None,
    )
    repo = lab.parents[1] if lab else root.parents[1]
    prefix = str(root.relative_to(lab)) + "/" if lab and lab != root else ""
    from ..assets.generated import inventory as all_products

    generated = (
        {
            row["path"].removeprefix("shared/print-lab/" + prefix): row
            for row in all_products(repo)
            if row["path"].startswith("shared/print-lab/" + prefix)
        }
        if prefix
        else workshop_paths(repo)
        if lab
        else {}
    )

    def hash_of(path):
        source = root / path
        if not source.is_file() and str(path) in generated:
            source = resolve(repo, generated[str(path)]["path"])
        return hashlib.sha256(source.read_bytes()).hexdigest()

    parts = {}
    for part, info in inventory.items():
        for ext, expected in info["sha256"].items():
            folder = "models" if ext == "py" else "solids"
            if hash_of(f"{folder}/{part}.{ext}") != expected:
                raise ValueError(f"Stale {ext} for {part}")
        cost = data[part]
        if (
            cost["mesh"] != info["sha256"]["stl"]
            or min(cost["g"], cost["seconds"], cost["copies"]) <= 0
        ):
            raise ValueError(f"Re-slice {part}")
        parts[part] = dict(
            g=cost["g"],
            seconds=cost["seconds"],
            copies=cost["copies"],
            dimensions_mm=info["size_mm"],
        )
    # Fingerprint the files that tie derived geometry, previews and estimates together.
    hashes = {
        p.relative_to(root).as_posix(): hash_of(p.relative_to(root))
        for pattern in (
            "pla.ini",
            "mesh_policy.py",
            "product-keys.json",
            "incremental.py",
            "comparison.py",
            "rebuild.py",
            "bills.json",
            "seasons.json",
            "models/workshop_geometry/*.json",
            "models/workshop_geometry/*.py",
            "previews/*.png",
            "assemblies/*.png",
            "assemblies/*.step",
            "solids/inventory.json",
            "slicing.json",
            "plans.json",
            "lessons.json",
            "generate.py",
            "preview.py",
            "slice.py",
            "assemblies/*.py",
        )
        for p in sorted(root.glob(pattern))
    }
    for name in generated:
        if name.startswith(("previews/", "assemblies/")):
            hashes[name] = hash_of(name)
    return dict(parts=parts, inputs=hashes)


def verify_workshop(root):
    current = measurements(root)
    baseline = json.loads((root / "verified.json").read_text())
    if current != baseline:
        changed = [
            key
            for key in (current["inputs"].keys() | baseline["inputs"].keys())
            if current["inputs"].get(key) != baseline["inputs"].get(key)
        ]
        regressions = {
            key: {
                field: round(v[field] - previous[field], 3)
                for field in ("g", "seconds", "copies")
                if v[field] > previous[field]
            }
            for key, v in current["parts"].items()
            if (previous := baseline["parts"].get(key))
        }
        raise ValueError(
            f"Workshop review needed for {sorted(changed)}. Increases: "
            + str({k: v for k, v in regressions.items() if v})
        )
    return len(current["parts"])


def estimates(root, price_per_kg=None):
    """Compare printed inputs. Keep unmeasured construction and purchased items explicit."""
    import math

    if price_per_kg is not None and (
        not math.isfinite(price_per_kg) or price_per_kg < 0
    ):
        raise ValueError("Expected a finite nonnegative price per kg")
    costs = json.loads((root / "slicing.json").read_text())
    bills = json.loads((root / "bills.json").read_text())
    result = {}
    for plan in json.loads((root / "plans.json").read_text()):
        order = bills[plan["id"]]
        options = method_estimates(plan, costs, order, price_per_kg)
        result[plan["id"]] = options
    return dict(schema=1, price_per_kg=price_per_kg, plans=result)


def method_estimates(plan, costs, order, price_per_kg=None):
    if not order["hybrid"] or any(
        type(q) is not int or not 0 < q <= plan["parts"][k]
        for k, q in order["hybrid"].items()
    ):
        raise ValueError("Invalid hybrid quantities")
    options = {}
    for name, parts, minutes in (
        ("conventional", {}, None),
        ("trial", {plan["first_print"]["part"]: 1}, None),
        ("hybrid", order["hybrid"], None),
        ("intensive", plan["parts"], plan["minutes"]),
    ):
        sums = {
            key: round(sum(costs[k][key] * qty for k, qty in parts.items()), 3)
            for key in ("g", "seconds")
        }
        options[name] = dict(
            printed_parts=parts,
            supplies=order.get(
                name + "_supplies",
                order["assembly"]
                if name == "intensive"
                else plan["first_print"]["test"],
            ),
            waste_g=None,
            **sums,
            filament_cost=round(sums["g"] * price_per_kg / 1000, 2)
            if price_per_kg is not None
            else None,
            assembly_minutes=minutes,
            purchased_materials_cost=None,
        )
    return options
