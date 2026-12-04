"""Key each product by its own tools, sources, verified inputs and outputs."""

from hashlib import sha256
from importlib.metadata import version
from functools import lru_cache
import json
import subprocess
from pathlib import Path
import shutil


def digest(path):
    return sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


@lru_cache
def tools():
    values = {
        name: version(name)
        for name in ("cadquery", "cadquery-ocp", "trimesh", "scipy", "pillow", "numpy")
    }
    binary = shutil.which("prusa-slicer")
    if binary:
        values["prusa-slicer"] = subprocess.check_output(
            ["dpkg-query", "-W", "-f=${Version}", "prusa-slicer"], text=True
        )
        values["slicer_sha256"] = digest(Path(binary))
    return values


def graph(root):
    models = root / "models"
    common = [digest(root / name) for name in ("generate.py", "mesh_policy.py")]
    versions = tools()
    helpers = {
        p.name: digest(p)
        for p in sorted((models / "workshop_geometry").glob("*"))
        if p.is_file()
    }
    slices = json.loads((root / "slicing.json").read_text())
    keys = {}

    def add(name, inputs, outputs, packages):
        deps = {p: versions.get(p) for p in packages}
        key = sha256(encode([deps, inputs])).hexdigest()
        keys[name] = {"input": key, "outputs": {p: digest(root / p) for p in outputs}}
        return key

    geometry = ("cadquery", "cadquery-ocp", "trimesh", "numpy")
    rendering = ("pillow", "trimesh", "numpy", "scipy")
    for p in sorted(models.glob("*.py")):
        part = p.stem
        helper = helpers if "workshop_geometry" in p.read_text() else {}
        identity = add(
            part,
            [digest(p), common, helper],
            [f"solids/{part}.{ext}" for ext in ("step", "stl")],
            geometry,
        )
        mesh = keys[part]["outputs"][f"solids/{part}.stl"]
        add(
            "preview/" + part,
            [identity, mesh, digest(root / "preview.py")],
            [f"previews/{part}.png"],
            rendering,
        )
        job = "slice/" + part
        add(
            job,
            [identity, mesh, digest(root / "slice.py"), digest(root / "pla.ini")],
            [],
            ("prusa-slicer", "slicer_sha256"),
        )
        keys[job]["outputs"][f"slices/{part}.json"] = (
            sha256(encode(slices[part])).hexdigest() if part in slices else None
        )
    add(
        "fits",
        [
            digest(root / "assemblies/fit.py"),
            helpers,
            *[
                keys[name]
                for name in (
                    "cross-pin",
                    "bore-ladder",
                    "coaster-joint-saddle",
                    "coaster-track-coupon",
                )
            ],
        ],
        [
            "assemblies/" + n
            for n in ("pin-fit.step", "track-joint.step", "checksums.json")
        ],
        geometry,
    )
    previews = {}
    for plan in json.loads((root / "plans.json").read_text()):
        if not plan.get("pieces"):
            continue
        name = plan["id"]
        view = plan.get("preview_id", name)
        outputs = [f"assemblies/{name}.step"]
        signature = [
            plan["pieces"],
            plan["view"],
            [list(plan["parts"]).index(x[0]) for x in plan["pieces"]],
        ]
        if view not in previews:
            previews[view] = signature
            outputs.extend(
                [f"assemblies/{view}-fit.png", f"assemblies/{view}-open.png"]
            )
        elif previews[view] != signature:
            raise ValueError(f"Inconsistent assembly preview {view}")
        add(
            "assembly/" + name,
            [
                digest(root / "assemblies/expand.py"),
                digest(root / "preview.py"),
                signature,
                [(p, keys[p]) for p in plan["parts"]],
            ],
            outputs,
            geometry + rendering,
        )
    return keys


def pending(root, full):
    file = root / "product-keys.json"
    old = {} if full or not file.is_file() else json.loads(file.read_text())
    current = graph(root)
    jobs = {
        k
        for k, v in current.items()
        if old.get(k) != v or None in v["outputs"].values()
    }
    for part in list(jobs):
        if "slice/" + part in current:
            jobs.update(("slice/" + part, "preview/" + part))
    return [k for k in current if k in jobs]


class ReviewJobs:
    """Reuse only a matching job with a complete set of byte-verified outputs."""

    def __init__(self, root, previous):
        self.root = root
        self.previous = previous
        self.records = {}
        record = previous / "review-jobs.json" if previous else None
        self.old = json.loads(record.read_text()) if record and record.is_file() else {}

    def run(self, name, inputs, outputs, generate):
        key = sha256(encode([tools(), digest(Path(__file__)), inputs])).hexdigest()
        old = self.old.get(name, {})
        if (
            old.get("input") == key
            and set(old["outputs"]) == set(outputs)
            and all(
                old["outputs"][p] and digest(self.previous / p) == old["outputs"][p]
                for p in outputs
            )
        ):
            for p in outputs:
                shutil.copyfile(self.previous / p, self.root / p)
            reused = True
        else:
            generate()
            reused = False
        self.records[name] = dict(
            input=key,
            reused=reused,
            outputs={p: digest(self.root / p) for p in outputs},
        )
        if not all(self.records[name]["outputs"].values()):
            raise ValueError("Missing output " + name)

    def save(self):
        (self.root / "review-jobs.json").write_text(
            json.dumps(self.records, indent=2) + "\n"
        )
