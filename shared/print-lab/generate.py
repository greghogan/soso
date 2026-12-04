"""Rebuild the shop solids with Python 3.12, cadquery==2.6.1 and trimesh==5.2.4 plus scipy==1.16.3.

Run from any directory. Only named Python models in this source tree are executed.
The ordinary site build packages the checked-in exports without a CAD dependency.
"""
from hashlib import sha256
from mesh_policy import MESH_DEFLECTION_MM, ANGULAR_TOLERANCE
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

import cadquery as cq
import trimesh

ROOT = Path(__file__).resolve().parent


def make(source, output):
    namespace={'__file__':str(source),'__name__':'workshop_model'}
    sys.path.insert(0,str(source.parent))
    try:
        # Preserve the authors' parameter checks even in an optimized parent process.
        exec(compile(source.read_bytes(),str(source),'exec',optimize=0),namespace)
    except AssertionError as exc:
        raise ValueError(f'{source.name}: invalid model parameters') from exc
    finally:
        sys.path.pop(0)
    model=namespace['part']
    shape = model.val() if isinstance(model, cq.Workplane) else model
    solids = shape.Solids()
    if len(solids) != 1 or not shape.isValid():
        raise ValueError(f'{source.name} must be one valid solid')
    solid = solids[0]
    bb = solid.BoundingBox()
    if not (abs(bb.zmin) < 1e-5 and solid.Volume() > 0):
        raise ValueError(f"{source.name}: expected abs(bb.zmin) < 1e-5 and solid.Volume() > 0")
    step = output / (source.stem + '.step')
    stl = output / (source.stem + '.stl')
    cq.exporters.export(solid, str(step))
    # The OpenCascade header contains the wall-clock time, unrelated to the geometry.
    step.write_bytes(re.sub(rb"'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d'", b"'2026-12-11T00:00:00'", step.read_bytes(), count=1))
    imported = cq.importers.importStep(str(step)).val()
    if not (imported.isValid() and len(imported.Solids()) == 1):
        raise ValueError(f"{source.name}: expected imported.isValid() and len(imported.Solids()) == 1")
    if not (abs(imported.Volume() / solid.Volume() - 1) < 1e-6):
        raise ValueError(f"{source.name}: expected abs(imported.Volume() / solid.Volume() - 1) < 1e-6")
    solid.exportStl(str(stl), tolerance=MESH_DEFLECTION_MM, angularTolerance=ANGULAR_TOLERANCE, relative=False, parallel=False)
    mesh = trimesh.load_mesh(stl)
    if not (mesh.is_volume and mesh.body_count == 1 and mesh.is_watertight and mesh.is_winding_consistent):
        raise ValueError(f"{source.name}: expected mesh.is_volume and mesh.body_count == 1 and mesh.is_watertight and mesh.is_winding_consistent")
    if not (abs(mesh.bounds[0, 2]) < 1e-5):
        raise ValueError(f"{source.name}: expected abs(mesh.bounds[0, 2]) < 1e-5")
    if not (abs(mesh.volume / solid.Volume() - 1) < .002):
        raise ValueError(f"{source.name}: expected abs(mesh.volume / solid.Volume() - 1) < .002")
    if not (max(abs(mesh.extents - [bb.xlen,bb.ylen,bb.zlen])) < .05):
        raise ValueError(f"{source.name}: expected max(abs(mesh.extents - [bb.xlen,bb.ylen,bb.zlen])) < .05")
    return {
        'size_mm': [round(dim, 3) for dim in (bb.xlen, bb.ylen, bb.zlen)],
        'volume_mm3': round(solid.Volume(), 2),
        'triangles': len(mesh.faces),
        'sha256': {f.suffix[1:]: sha256(f.read_bytes()).hexdigest() for f in (source, step, stl)}
    }


def main():
    target = ROOT / 'solids'
    target.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=target) as tmp:
        output = Path(tmp)
        selected=set(sys.argv[1:])
        previous=json.loads((target/"inventory.json").read_text()) if selected else {}
        inventory = {}
        for source in sorted((ROOT/'models').glob('*.py')):
            if selected and source.stem not in selected:
                inventory[source.stem]=previous[source.stem]
                continue
            inventory[source.stem] = make(source, output)
            print(source.stem, inventory[source.stem]['size_mm'], flush=True)
        (output/'inventory.json').write_text(json.dumps(inventory, indent=2) + '\n')
        for f in output.iterdir():
            f.replace(target/f.name)


if __name__ == '__main__':
    main()
