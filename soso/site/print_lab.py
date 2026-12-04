"""Add removable workshop examples to the assembly lessons they support.

The site builder reads verified exports. No CAD engine or slicer is required.
"""

from functools import lru_cache
from .workshop import method_estimates
from .seasons import WorkshopProfile
from hashlib import sha256
from .lessons import LessonParser
from html import escape
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[2] / "shared" / "print-lab"
LESSONS = json.loads((ROOT / "lessons.json").read_text())


SEASONS = json.loads((ROOT / "seasons.json").read_text())
DEFAULT_YEAR = max(SEASONS)


STEPS = (
    ("conventional", "Conventional"),
    ("hybrid", "Hybrid"),
    ("intensive", "Print-intensive"),
    ("assembly", "Assembly and hardware"),
    ("test", "Compare the builds"),
    ("limit", "Limits"),
)


def without_examples(text):
    from .markup import Markup

    tree = Markup(text, ("details",))
    return tree.edit(
        [(n.start, n.end, "") for n in tree.nodes if n.end and n.has("print-lab")]
    )


class Workshop:
    def __init__(self, root):
        self.repo = ROOT.parents[1]
        self.ROOT = root

        def read(name):
            return json.loads((root / name).read_text())

        self.SOLIDS = read("solids/inventory.json")
        self.SLICING = read("slicing.json")
        self.PLANS = read("plans.json")
        self.BILLS = read("bills.json")
        self.INTERFACES = read("models/workshop_geometry/interfaces.json")
        self.LESSONS = LESSONS

    def methods(self, group):
        return method_estimates(group, self.SLICING, self.BILLS[group["id"]])

    def product(self, path):
        if path.is_file() and not path.is_symlink():
            return path
        from ..assets.generated import resolve

        return resolve(self.repo, path.relative_to(self.repo))

    def plans_for(self, year):
        wanted = SEASONS[str(year)]["plans"]
        catalog = {p["id"]: p for p in self.PLANS}
        return [catalog[key] for key in wanted]

    def first_print(self, group):
        trial = group["first_print"]
        name = trial["part"]
        estimate = self.methods(group)["trial"]
        return (
            f"1 × {name} · PLA estimate {estimate['g']:.2f} g, "
            f"{round(estimate['seconds'] / 60)} min. {trial['test']}"
        )

    def plan_summary(self, group):
        parts = group["parts"]
        totals = self.methods(group)["intensive"]
        grams = totals["g"]
        minutes = round(totals["seconds"] / 60)
        return (
            f"Optional full set · {sum(parts.values())} {'piece' if sum(parts.values()) == 1 else 'pieces'} · PLA profile estimate {grams:.1f} g, "
            f"{minutes} min printing and {group['minutes']} min hands-on after printing"
        )

    def part_list(self, group):
        return " · ".join(f"{qty} × {name}" for name, qty in group["parts"].items())

    def method_table(self, group):
        bill = self.BILLS[group["id"]]
        rows = []
        labels = {
            "conventional": "Conventional",
            "trial": "First trial",
            "hybrid": "Hybrid",
            "intensive": "Print-intensive",
        }
        for key, totals in self.methods(group).items():
            method = labels[key]
            parts = totals["printed_parts"]
            pieces = (
                " · ".join(f"{n} × {part}" for part, n in parts.items())
                or "No printed parts"
            )
            grams = totals["g"]
            minutes = round(totals["seconds"] / 60)
            rows.append(
                f'<tr><th scope="row">{method}</th><td>{escape(pieces)}</td><td>{grams:.2f} g</td><td>{minutes} min</td></tr>'
            )
        fit = ""
        if group["id"] == "engineering-cad-c":
            station = self.INTERFACES["station"]
            pin, play = station["pin_mm"], station["diametral_play_mm"]
            fit = f"<p>Station pin {pin:g} mm · bore {pin + play:g} mm · diametral clearance {play:g} mm.</p>"
        return (
            '<div class="table-wrap"><table><caption>Estimated PLA and machine time</caption>'
            "<thead><tr><th>Method</th><th>Print list</th><th>PLA</th><th>Time</th></tr></thead><tbody>"
            + "".join(rows)
            + "</tbody></table></div><p>Hybrid supplies · "
            + escape(bill["hybrid_supplies"])
            + ". Estimates exclude failed prints, purchased items and hands-on time.</p>"
            + fit
        )

    def hybrid_summary(self, group):
        bill = self.BILLS[group["id"]]
        parts = bill["hybrid"]
        totals = self.methods(group)["hybrid"]
        grams = totals["g"]
        minutes = round(totals["seconds"] / 60)
        names = " · ".join(f"{n} × {k}" for k, n in parts.items())
        return (
            f'<p class="set-info"><strong>Hybrid · {grams:.2f} g PLA · {minutes} min</strong> &nbsp;'
            f"{escape(names)}<br>{escape(bill['hybrid_supplies'])}</p>"
        )

    def plan_html(
        self, group, folder="workshop", *, source_images=False, compact=False
    ):
        key = group.get("preview_id", group["id"]) if source_images else group["id"]
        views = ""
        if group.get("pieces"):
            images = "".join(
                f'<figure><img loading="lazy" width="800" height="520" '
                f'src="{folder}/{key}-{suffix}.png" alt="{escape(group["name"])} · {caption}">'
                f"<figcaption>{caption}</figcaption></figure>"
                for suffix, caption in [
                    ("fit", "Fitted detail"),
                    ("open", "Exploded detail"),
                ]
            )
            views = f'<div class="plan-views">{images}</div>'
        paragraphs = "".join(
            f"<p><strong>{label}</strong> &nbsp;{escape(group[field])}</p>"
            for field, label in STEPS
        )
        return (
            f'<div class="build-plan">{views}'
            f'<p class="set-info"><strong>First print if needed</strong> &nbsp;{escape(self.first_print(group))}</p>'
            f"{paragraphs}{self.hybrid_summary(group) if compact else self.method_table(group)}"
            f'<p class="set-info"><strong>{self.plan_summary(group)}</strong><br>'
            f"{escape(self.part_list(group))}</p></div>"
        )

    def plan_files(self, group):
        key = group["id"]
        files = {}
        if group.get("pieces"):
            # Downloads keep stable event filenames even when plans share a preview.
            folder = self.ROOT / "assemblies"
            files[f"plans/{key}.step"] = self.product(
                folder / f"{key}.step"
            ).read_bytes()
            preview = group.get("preview_id", key)
            for suffix in ("-fit.png", "-open.png"):
                files["plans/" + key + suffix] = self.product(
                    folder / (preview + suffix)
                ).read_bytes()
        notes = [
            f"# {group['name']}",
            "## First print if needed",
            self.first_print(group),
            self.plan_summary(group),
            self.part_list(group),
        ]
        supplies = self.BILLS[key]
        hybrid = " · ".join(
            f"{count} × {name}" for name, count in supplies["hybrid"].items()
        )
        notes.extend(["## Hybrid materials", hybrid, supplies["hybrid_supplies"]])
        notes.extend(f"## {title}\n\n{group[field]}" for field, title in STEPS)
        files[f"plans/{key}.md"] = ("\n\n".join(notes) + "\n").encode()
        return files

    def lessons(self, event):
        return LESSONS.get(str(event["year"]), {}).get(event["slug"], {})

    def filename(self, event):
        return f"{event['slug']}-{event['year']}-workshop.zip"

    def model_files(self, name):
        files = {}
        for ext, folder in [
            ("md", "models"),
            ("py", "models"),
            ("step", "solids"),
            ("stl", "solids"),
            ("png", "previews"),
        ]:
            path = self.ROOT / folder / (name + "." + ext)
            data = self.product(path).read_bytes()
            if (
                ext in ("py", "step", "stl")
                and sha256(data).hexdigest() != self.SOLIDS[name]["sha256"][ext]
            ):
                raise ValueError(f"Regenerate and verify the CAD exports for {name}")
            files[name + "/" + path.name] = data
        if b"from workshop_geometry import" in files[f"{name}/{name}.py"]:
            files[f"{name}/workshop_geometry/interfaces.json"] = (
                self.ROOT / "models/workshop_geometry/interfaces.json"
            ).read_bytes()
            files[f"{name}/workshop_geometry/__init__.py"] = (
                self.ROOT / "models/workshop_geometry/__init__.py"
            ).read_bytes()
        if self.SOLIDS[name]["sha256"]["stl"] != self.SLICING[name]["mesh"]:
            raise ValueError(f"Update the slicer estimates for {name}")
        return files

    def estimates(self, name):
        spec, sliced = self.SOLIDS[name], self.SLICING[name]
        dims = " × ".join(f"{n:g}" for n in spec["size_mm"])
        copies = sliced["copies"]
        return (
            f"{dims} mm · {copies} {'copy' if copies == 1 else 'copies'} · "
            f"PLA profile per copy {sliced['g']:.2f} g and {round(sliced['seconds'] / 60)} min"
        )

    def package(self, names, slug=None, year=DEFAULT_YEAR):
        from .package_distributions import zipped
        from .build_standalone import license_files

        files = {
            "README.md": (self.ROOT / "README.md").read_bytes(),
            "models/workshop_geometry/interfaces.json": (
                self.ROOT / "models/workshop_geometry/interfaces.json"
            ).read_bytes(),
        }
        files.update(license_files(self.repo))
        inventory = {}
        for name in sorted(set(names)):
            files.update(self.model_files(name))
            inventory[name] = {**self.SOLIDS[name], "estimate": self.SLICING[name]}
        comparisons = {}
        for group in self.plans_for(year):
            if set(group["parts"]) <= inventory.keys() and (
                slug is None or slug in group["events"]
            ):
                files.update(self.plan_files(group))
                comparisons[group["id"]] = self.methods(group)
        files["methods.json"] = (json.dumps(comparisons, indent=2) + "\n").encode()
        files["inventory.json"] = (json.dumps(inventory, indent=2) + "\n").encode()
        files["print-list.txt"] = (
            "Optional parts. Start with scrap materials and check the first print in plans/ before making a set.\n\n"
            + "".join(f"{n}\n{self.estimates(n)}\n\n" for n in inventory)
        ).encode()
        return zipped(files)

    def assets(self, event):
        names = {name for group in self.lessons(event).values() for name in group}
        if not names:
            return {}
        files = {
            f"workshop/{name}.png": self.product(
                self.ROOT / "previews" / (name + ".png")
            ).read_bytes()
            for name in names
        }
        for group in self.plans_for(event["year"]):
            if event["slug"] in group["events"]:
                for path, data in self.plan_files(group).items():
                    if path.endswith(".png"):
                        files["workshop/" + Path(path).name] = data
        files["workshop/" + self.filename(event)] = self.package(
            names, event["slug"], event["year"]
        )
        return files

    def panel(self, event, lesson, names):
        headings = []
        parts = []
        for name in names:
            note = (self.ROOT / "models" / (name + ".md")).read_text().strip()
            title, *paragraphs = note.split("\n\n")
            title = escape(title.removeprefix("# "))
            headings.append(title)
            text = "".join(
                "<p>"
                + re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escape(p))
                + "</p>"
                for p in paragraphs
            )
            parts.append(
                f'<div class="print-example"><img loading="lazy" width="800" height="520" '
                f'src="workshop/{name}.png" alt="{title}">'
                f'<div><strong>{title}</strong><p class="print-spec">{self.estimates(name)}</p>'
                f"{text}</div></div>"
            )
        plan = next(
            (
                g
                for g in self.plans_for(event["year"])
                if g["events"].get(event["slug"]) == lesson
            ),
            None,
        )
        heading = "3D printing · " + " and ".join(headings)
        comparison = ""
        if plan:
            heading = "Compare three builds · " + escape(plan["name"])
            comparison = self.plan_html(plan)
        return (
            '<details class="print-lab"><summary>'
            + heading
            + "</summary>"
            + comparison
            + "".join(parts)
            + "<p>Workshop practice only. Leave these examples at home. Check the fit on your printer.</p>"
            + f'<a href="workshop/{self.filename(event)}" download="{self.filename(event)}">Download this guide’s workshop files '
            + "(ZIP) · STL, STEP, CadQuery and instructions</a></details>"
        )

    def add_examples(self, text, event):
        from .markup import Markup

        text = without_examples(text)
        assigned = self.lessons(event)
        if not assigned:
            return text
        records = LessonParser(text).lessons
        inserts = []
        for lesson, names in assigned.items():
            if lesson not in records:
                raise ValueError(f"Missing workshop lesson {event['slug']}#{lesson}")
            inserts.append(
                (records[lesson].insert_at, self.panel(event, lesson, names))
            )
        return Markup(text, ()).edit([(at, at, block) for at, block in inserts])


@lru_cache(maxsize=None)
def _load(root):
    return Workshop(root)


def edition(year):
    return _load(WorkshopProfile(ROOT, SEASONS.get(str(year), {})).directory)


def package(names, slug=None, year=DEFAULT_YEAR):
    return edition(year).package(names, slug, year)


def assets(event):
    return edition(event["year"]).assets(event)


def add_examples(text, event):
    return edition(event["year"]).add_examples(text, event)


def plans_for(year):
    return edition(year).plans_for(year)


# Standalone model tooling operates on the current working designs.
current = _load(ROOT)
SOLIDS = current.SOLIDS
PLANS = current.PLANS
SLICING = current.SLICING
product = current.product
first_print = current.first_print
plan_summary = current.plan_summary
part_list = current.part_list
method_table = current.method_table
hybrid_summary = current.hybrid_summary
plan_html = current.plan_html
plan_files = current.plan_files
lessons = current.lessons
filename = current.filename
model_files = current.model_files
estimates = current.estimates
panel = current.panel
