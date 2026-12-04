"""Export the fit and exploded views of the supplied assemblies from plans.json."""
import json
from pathlib import Path
import sys
import cadquery as cq
import numpy as np
import trimesh
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
import preview

COLORS = [(28, 135, 140), (225, 112, 38), (71, 103, 167), (143, 95, 145), (111, 142, 46)]


def view(meshes, shades, camera, path):
    mesh = trimesh.util.concatenate(meshes)
    colors = np.repeat(np.array(shades, dtype=np.float32), [len(x.faces) for x in meshes], axis=0)
    triangles, normals = preview.project(mesh, camera)
    depth, owner = preview.rasterize(triangles, normals)
    light, rim = preview.shading(depth, normals.astype(np.float32)[owner])
    rgb = np.empty((*owner.shape, 3), np.uint8)
    for c in range(3):
        v = colors[owner, c] * (.21 + .88*light) + 30*light + rim*55
        rgb[...,c] = np.clip(np.where(owner<0,255,v),0,255)
    Image.fromarray(rgb).resize(preview.SIZE,Image.Resampling.LANCZOS).save(path)


def build(group, rendered):
    name = group['id']
    bodies, meshes, opened, shades = [], [], [], []
    assembly = cq.Assembly(name=name)
    for i,(part,angles,offset,delta) in enumerate(group['pieces']):
        source = ROOT/'solids'/part
        shape = cq.importers.importStep(str(source.with_suffix('.step'))).val()
        mesh = trimesh.load_mesh(source.with_suffix('.stl'))
        for axis,angle in zip(np.eye(3),angles):
            if angle:
                shape = shape.rotate((0,0,0),tuple(axis),angle)
                mesh.apply_transform(trimesh.transformations.rotation_matrix(np.deg2rad(angle),axis))
        shape = shape.translate(tuple(offset))
        mesh.apply_translation(offset)
        for other in bodies:
            if not (shape.intersect(other).Volume() < .0001):
                raise ValueError(f"{name}: expected shape.intersect(other).Volume() < .0001")
        shade = COLORS[list(group['parts']).index(part)]
        assembly.add(shape,name=f'{i+1}-{part}',color=cq.Color(*(n/255 for n in shade)))
        bodies.append(shape)
        meshes.append(mesh)
        shades.append(shade)
        opened.append(mesh.copy().apply_translation(delta))
    path = HERE/(name+'.step')
    assembly.export(str(path))
    check = cq.importers.importStep(str(path)).val()
    if not (check.isValid() and len(check.Solids())==len(bodies)):
        raise ValueError(f"{name}: expected check.isValid() and len(check.Solids())==len(bodies)")
    for part in bodies:
        if not (any((s.Center()-part.Center()).Length < .001 and abs(s.Volume()-part.Volume()) < .01 for s in check.Solids())):
            raise ValueError(f"{name}: expected any((s.Center()-part.Center()).Length < .001 and abs(s.Volume()-part.Volume()) < .01 for s in check.Solids())")
    key = group.get('preview_id', name)
    signature = group['pieces'], group['view'], shades
    if key not in rendered:
        for suffix,parts in [('fit',meshes), ('open',opened)]:
            view(parts, shades, group['view'], HERE/f'{key}-{suffix}.png')
        rendered[key] = signature
    elif rendered[key] != signature:
        raise ValueError(f'{name} needs a separate preview from {key}')
    print(name, len(bodies),flush=True)


if __name__=='__main__':
    rendered = {}
    for design in json.loads((ROOT/'plans.json').read_text()):
        if design.get('pieces') and (len(sys.argv)==1 or design['id'] in sys.argv[1:]):
            build(design, rendered)
