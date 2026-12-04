"""Compare exported solids and mesh placement independently of file metadata."""

from pathlib import Path
import json
import cadquery as cq
import numpy as np
import trimesh
from scipy.spatial import cKDTree


# Match the absolute STL chordal deflection in generate.py. Analytical STEP
# checks have their own tighter thresholds and are never reduced to mesh tests.
from mesh_policy import MESH_DEFLECTION_MM


def distance(a, b):
    return max(float(cKDTree(x).query(y)[0].max()) for x, y in ((a, b), (b, a)))


def surface_distance(a, b):
    # Different kernels may triangulate a planar polygon with entirely different
    # interior vertices. Measure distance to the opposite surface in both directions.
    farthest = 0.0
    for source, target in ((a, b), (b, a)):
        probes = np.vstack((source.vertices, source.triangles_center))
        ref = np.vstack((target.vertices, target.triangles_center))
        distances = cKDTree(ref).query(probes)[0]
        unmatched = probes[distances > 1e-6]
        if not len(unmatched):
            continue
        # A point within tolerance of a triangle must also be inside its
        # expanded bounds. Use exact point-to-triangle distances on that subset.
        triangles = target.triangles
        low = triangles.min(axis=1) - MESH_DEFLECTION_MM
        high = triangles.max(axis=1) + MESH_DEFLECTION_MM
        for pt in unmatched:
            hit = (low[:, 0] <= pt[0]) & (high[:, 0] >= pt[0])
            for axis in (1, 2):
                hit &= (low[:, axis] <= pt[axis]) & (high[:, axis] >= pt[axis])
            if not hit.any():
                # A witness outside all bounds suffices to flag the part.
                return float(trimesh.proximity.closest_point_naive(target, [pt])[1][0])
            candidates = triangles[hit]
            closest = trimesh.triangles.closest_point(
                candidates, np.broadcast_to(pt, (len(candidates), 3))
            )
            delta = float(np.linalg.norm(closest - pt, axis=1).min())
            if delta > MESH_DEFLECTION_MM:
                return float(trimesh.proximity.closest_point_naive(target, [pt])[1][0])
            farthest = max(farthest, delta)
    return farthest


def solid(path):
    solids = cq.importers.importStep(str(path)).solids().vals()
    if not solids or any(not s.isValid() for s in solids):
        raise ValueError(f"Invalid STEP {path}")
    return cq.Compound.makeCompound(solids)


def compare(root, dest):
    results = {}
    for sub in ("solids", "assemblies"):
        before = {p.name for p in (root / sub).glob("*.step")}
        after = {p.name for p in (dest / sub).glob("*.step")}
        if before != after:
            raise ValueError(f"Review changed part list {before ^ after}")
        for name in sorted(before):
            path = Path(sub) / name
            a, b = (solid(base / path) for base in (root, dest))
            metrics = {
                "solids": abs(len(a.Solids()) - len(b.Solids())),
                "volume_fraction": abs(b.Volume() / a.Volume() - 1),
                "area_fraction": abs(b.Area() / a.Area() - 1),
                "center_mm": (a.Center() - b.Center()).Length,
                "vertices_mm": distance(
                    *[[v.toTuple() for v in shape.Vertices()] for shape in (a, b)]
                ),
            }
            if sub == "solids":
                x, y = (
                    trimesh.load_mesh(base / path.with_suffix(".stl"))
                    for base in (root, dest)
                )
                metrics.update(
                    bounds_mm=float(np.abs(x.bounds - y.bounds).max()),
                    sampled_surface_mm=surface_distance(x, y),
                    mesh_volume_fraction=abs(float(y.volume / x.volume) - 1),
                )
            results[str(path)] = metrics
    changed = [
        key
        for key, metrics in results.items()
        if any(
            v
            > (
                MESH_DEFLECTION_MM
                if k == "sampled_surface_mm"
                else 0.01
                if k.endswith("_mm")
                else 1e-5
            )
            for k, v in metrics.items()
        )
    ]
    (dest / "geometry.json").write_text(
        json.dumps(
            dict(
                schema=1,
                stl_deflection_mm=MESH_DEFLECTION_MM,
                changes=changed,
                deltas=results,
            ),
            indent=2,
        )
        + "\n"
    )
    return changed


def circular_features(path):
    # Horizontal circular edges can represent a pin, a recess or a through-hole.
    features = set()
    for edge in solid(path).Edges():
        if edge.geomType() != "CIRCLE" or edge.BoundingBox().zlen > 1e-4:
            continue
        if not edge.IsClosed():
            continue
        x, y, _ = edge.arcCenter().toTuple()
        features.add(tuple(round(v, 3) for v in (x, y, 2 * edge.radius())))
    return sorted(features)
