"""Optional CPU previews from the exported STL meshes. Needs NumPy, Pillow and trimesh.

Run after generate.py. The normal guide build uses the checked-in PNGs.
The views use parallel projection and a fixed scale within each image.
"""
from math import cos, radians, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import trimesh

ROOT = Path(__file__).resolve().parent
SIZE = (800, 520)
AA = 3
W, H = (n * AA for n in SIZE)
# Azimuth from the front (-Y), then elevation. Show locating faces and slots.
VIEWS = {
    "axle-v-block": (-23, 41),
    "bore-ladder": (28, 46),
    "canopy-corner-template": (-44, 47),
    "coaster-joint-saddle": (22, 47),
    "coaster-track-coupon": (86, 30),
    "coin-throat": (135, 60),
    "cross-pin": (35, 25),
    "glider-tip-jig": (-26, 34),
    "hover-shutter-gauge": (61, 39),
    "hyd-rail-gauge": (123, 60),
    "model-square": (-42, 42),
    "scrambler-axle-square": (67, 42),
    "sorter-windows": (26, 46),
    "spacing-comb": (149, 45),
    "thermo-stop-template": (-14, 47),
    "water-stem-coupon": (24, 67),
    "water-stem-jig": (-30, 67),
    "wright-tip-block": (61, 35),
}


def project(mesh, view):
    a, b = map(radians, view)
    # Screen coordinates right, down, toward viewer.
    axes = np.array([[cos(a), sin(a), 0], [sin(a)*sin(b), -cos(a)*sin(b), -cos(b)],
                     [sin(a)*cos(b), -cos(a)*cos(b), sin(b)]])
    xyz = mesh.vertices @ axes.T
    xyz -= (xyz.min(0) + xyz.max(0)) / 2
    xyz *= min((.89*W, .84*H) / np.ptp(xyz[:, :2], axis=0))
    xyz += ((W - 1) / 2, .485*H, 0)
    return xyz[mesh.faces], mesh.face_normals @ axes.T


def rasterize(triangles, normals):
    """Barycentric visibility at every subpixel, including deep bores."""
    depth = np.full((H, W), -1e5, dtype=np.float32)
    owner = np.full((H, W), -1, dtype=np.int32)
    for i in np.flatnonzero(normals[:, 2] > 1e-9):
        t = triangles[i]
        x0, y0 = np.floor(t[:, :2].min(0)).astype(int)
        x1, y1 = np.ceil(t[:, :2].max(0)).astype(int) + 1
        (x, y, z), u, v = t[0], t[1] - t[0], t[2] - t[0]
        det = u[0]*v[1] - u[1]*v[0]
        if abs(det) < 1e-10:
            continue
        dy, dx = np.ogrid[y0:y1, x0:x1]
        dx, dy = dx - x, dy - y
        a = (dx*v[1] - dy*v[0]) / det
        b = (dy*u[0] - dx*u[1]) / det
        d = z + a*u[2] + b*v[2]
        old = depth[y0:y1, x0:x1]
        visible = (a >= -1e-8) & (b >= -1e-8) & (a+b <= 1.00000001) & (d > old)
        old[visible] = d[visible]
        owner[y0:y1, x0:x1][visible] = i
    return depth, owner


def shading(depth, normal):
    """Finite-radius ambient occlusion and a fine highlight on visible rims."""
    nx, ny, nz = normal.transpose(2, 0, 1)
    light = np.maximum(0, -.56*nx - .63*ny + .54*nz)
    shade = .15 + .68*light + .12*nz + .08*light**8
    rim = np.zeros_like(depth)
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        gap = depth - np.roll(depth, (-dy, -dx), (0, 1))
        rim = np.maximum(rim, np.clip((gap*nz - nx*dx - ny*dy) / 4, 0, 1))
    # Sample a local horizon at output resolution, excluding the background.
    d = depth[::AA, ::AA] / AA
    x, y, z = normal[::AA, ::AA].transpose(2, 0, 1)
    occlusion = np.zeros_like(d)
    for angle in range(0, 360, 30):
        horizon = np.zeros_like(d)
        for r in (3, 6, 10, 15, 23, 34, 48):
            dx, dy = round(r*cos(radians(angle))), round(r*sin(radians(angle)))
            dz = np.roll(d, (-dy, -dx), (0, 1)) - d
            sky = (x*dx + y*dy + z*dz) / np.sqrt(dx*dx + dy*dy + dz*dz)
            horizon = np.maximum(horizon, sky * (1 - r/85) * (dz > -2*H))
        occlusion += horizon / 12
    ao = Image.fromarray(np.uint8(255*occlusion)).filter(ImageFilter.GaussianBlur(2.5))
    shade *= 1 - np.asarray(ao.resize((W, H)), dtype=np.float32)/255
    return shade, rim


def render(path):
    mesh = trimesh.load_mesh(path)
    triangles, normals = project(mesh, VIEWS.get(path.stem, (32, 37)))
    depth, owner = rasterize(triangles, normals)
    shade, rim = shading(depth, normals.astype(np.float32)[owner])
    # Ground contact uses the exact print footprint, with a soft diffuse penumbra.
    foot = Image.new("L", (W, H))
    draw = ImageDraw.Draw(foot)
    for t in triangles[(mesh.triangles[:, :, 2] < 1e-5).all(axis=1)]:
        draw.polygon((t[:, :2] + (2*AA, 3*AA)).ravel().tolist(), fill=255)
    shadow = sum(np.asarray(foot.filter(ImageFilter.GaussianBlur(AA*r)), dtype=np.float32)*k
                 for r, k in ((4, .21), (14, .12)))
    yy, xx = np.ogrid[:H, :W]
    shade *= 1.18 - .15*xx/W - .17*yy/H
    rgb = np.empty((H, W, 3), np.uint8)
    for c, (base, gain) in enumerate(((3, 50), (31, 136), (49, 124))):
        ink = base + shade*gain + rim*(40 + 100*shade)
        rgb[..., c] = np.clip(np.where(owner < 0, 255 - shadow*(1 - c*.12), ink), 0, 255)
    return Image.fromarray(rgb).resize(SIZE, Image.Resampling.LANCZOS)


if __name__ == "__main__":
    output = ROOT / "previews"
    output.mkdir(exist_ok=True)
    for stl in sorted((ROOT / "solids").glob("*.stl")):
        import sys
        if sys.argv[1:] and stl.stem not in sys.argv[1:]:
            continue
        render(stl).save(output / (stl.stem + ".png"))
        print(stl.stem, flush=True)
