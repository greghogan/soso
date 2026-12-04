from __future__ import annotations
import argparse, json, os, shutil, subprocess, sys
from provenance import atlas as load_atlas, supplemental as load_supplemental
from .worksheets import attach_prints
from .forms import entry
from .context import GuideContext
from .model import Guide
from .content import Content, describe_lesson
from .html import HTMLRenderer
from .latex import LatexRenderer
from .illustrations import Illustrations


class Renderer:
    def __init__(self, event):
        self.context = GuideContext(event)
        self.content = Content(self.context)
        self.art = Illustrations(self.context, self.content)
        self.web = HTMLRenderer(self.context, self.content, self.art)
        self.latex = LatexRenderer(self.context, self.content, self.art)

    def main(self, argv=None):
        parser = argparse.ArgumentParser()
        parser.add_argument("--web-only", action="store_true")
        parser.add_argument("--allow-missing", action="store_true")
        args = parser.parse_args(argv)
        reuse = (
            set(os.getenv("SOSO_REUSE_GUIDES", "").split())
            if os.getenv("SOSO_STAGE_OUTPUTS") == "1"
            else set()
        )
        for p in [self.context.WEB, self.context.BUILD, self.context.OUT / "research"]:
            p.mkdir(parents=True, exist_ok=True)
        diagram_generator = self.context.SRC / "diagrams/generate.py"
        if diagram_generator.is_file() and "diagrams" not in reuse:
            subprocess.run(
                [
                    sys.executable,
                    str(diagram_generator),
                    "--output",
                    str(self.context.GENERATED_DIAGRAMS),
                ],
                check=True,
            )
        registry = self.content.load_sources()
        document = os.getenv("SOSO_DOCUMENT")
        if not document:
            self.web.prepare_interactive_assets()
        bundles = []
        for kind, name, title, description in self.context.SPECS:
            if document and document != kind:
                continue
            p = self.context.SRC / name
            if not p.exists():
                self.context.MISSING.append("guide source: " + str(p))
                continue
            lessons, meta = self.content.load_guide(p)
            if kind == "study" and self.context.CONFIG.get("atlas"):
                atlas = load_atlas(
                    self.context.ATLAS_EVENT, self.context.CONFIG["atlas"]
                )
                supplemental = (
                    load_supplemental(
                        self.context.ATLAS_EVENT,
                        self.context.CONFIG["supplemental_images"],
                    )
                    if self.context.CONFIG.get("supplemental_images")
                    else []
                )
                for row in atlas["organisms"]:
                    lesson = {
                        "id": "water-id-" + row["id"],
                        "_asset_event": self.context.ATLAS_EVENT,
                        "chapter": "Reef identification atlas",
                        "title": row["name"],
                        "deck": row["scientific_name"],
                        "panels": [
                            ["Recognize", row["diagnostic"]],
                            ["Ecology and interpretation", row["ecology"]],
                            [
                                "Life cycle and event grouping",
                                row["life_cycle"]
                                + " "
                                + row["region"]
                                + ". Event groupings are not exhaustive geographic ranges.",
                            ],
                        ],
                        "question": row["question"],
                        "answer": row["answer"],
                        "sources": row.get("sources", []),
                    }
                    if row.get("image"):
                        lesson["figure"] = {
                            "file": row["image"],
                            "atlas_photo": row["source_id"],
                            "caption": row["caption"],
                            "alt": row["alt"],
                            "width_pt": 245,
                            "height_pt": 190,
                        }
                        lesson["paired_panels"] = 3
                        credit = "image-" + row["id"]
                        self.context.REG[credit] = {
                            "id": credit,
                            "title": row["source_title"],
                            "url": row["image_source"],
                            "note": row["caption"]
                            + " Changes: "
                            + row["source_changes"],
                            "license_url": row["image_license_url"],
                        }
                        lesson["sources"] = list(lesson["sources"]) + [credit]
                    for photo in supplemental:
                        if photo["organism_id"] != row["id"]:
                            continue
                        caption = photo["caption"] + " " + photo["credit"] + "."
                        lesson.setdefault("figures", []).append(
                            {
                                "file": photo["path"],
                                "atlas_photo": photo["source_id"],
                                "caption": caption,
                                "alt": photo["alt"],
                                "width_pt": 300,
                                "height_pt": 185,
                                "after_panel": 2,
                                "detail": photo.get("detail", {}),
                            }
                        )
                        credit = "image-" + photo["id"]
                        self.context.REG[credit] = {
                            "id": credit,
                            "title": photo["source_title"],
                            "url": photo["description_url"],
                            "note": caption + " Changes: " + photo["source_changes"],
                            "license_url": photo["license_url"],
                        }
                        lesson["sources"].append(credit)
                    lessons.append(lesson)
            bundles.append(
                Guide.prepare(
                    kind,
                    meta.get("title", title),
                    meta.get("description", description),
                    lessons,
                    self.content,
                    self.art,
                )
            )
            for d in bundles[-1].lessons:
                for sid in self.content.source_ids(d):
                    if sid not in self.context.REG:
                        self.context.MISSING.append("source: " + sid)
        if self.context.MISSING and not args.allow_missing:
            raise SystemExit(
                "Missing required inputs:\n"
                + "\n".join(sorted(set(self.context.MISSING)))
            )
        if self.context.MISSING:
            self.context.WARNINGS.extend(sorted(set(self.context.MISSING)))
        if document:
            if len(bundles) != 1:
                raise ValueError(f"No unique PDF spec for {document}")
            self.latex.render_pdf(*bundles[0])
            return
        shutil.copy2(
            self.context.SHARED / "thermo-style.css", self.context.WEB / "style.css"
        )
        shutil.copy2(
            self.context.SHARED / "reader-interactions.js",
            self.context.WEB / "guide.js",
        )
        if any(
            "opening_plate" in d for _, _, _, lessons, _ in bundles for d in lessons
        ):
            with (self.context.WEB / "style.css").open("a") as css:
                css.write(
                    "\n" + (self.context.SHARED / "opening_plate.css").read_text()
                )
        outputs = []
        if any(
            f.get("detail", {}).get("locator")
            for *_, figmap in bundles
            for figures in figmap.values()
            for f in figures
        ):
            with (self.context.WEB / "style.css").open("a") as style:
                style.write((self.context.SHARED / "field_detail.css").read_text())
        for kind, title, description, lessons, figmap in bundles:
            page = self.web.render_web(kind, title, description, lessons, figmap)
            outputs.append(str(page))
            if not args.web_only and (
                kind not in reuse
                or not (self.context.OUT / (kind + "-guide.pdf")).is_file()
            ):
                outputs.append(
                    str(
                        self.latex.render_pdf(kind, title, description, lessons, figmap)
                    )
                )
            if not args.web_only:
                attach_prints(
                    page,
                    self.context.EVENT.parent.name,
                    items=[
                        entry(self.context.EVENT.parent.name, kind, row)
                        for row in lessons
                        if row.get("worksheet")
                    ],
                    generated=self.latex.render_sheets(
                        kind, title, lessons, reuse="worksheets" in reuse
                    ),
                )
            self.context.RECORDS.append(
                {
                    "lessons": [describe_lesson(d, figmap[d["id"]]) for d in lessons],
                    "kind": kind,
                    "lesson_count": len(lessons),
                    "panel_count": sum(len(self.content.panels(d)) for d in lessons),
                    "questions": sum(bool(d.get("question")) for d in lessons),
                    "answers": sum(d.get("answer") is not None for d in lessons),
                    "figure_placements": sum(len(v) for v in figmap.values()),
                    "ids": [d["id"] for d in lessons],
                }
            )
        self.web.render_landing(
            [
                (kind, title, description, len(lessons))
                for kind, title, description, lessons, figmap in bundles
            ]
        )
        report = {
            "schema": 2,
            "outputs": outputs,
            "guides": self.context.RECORDS,
            "source_registry": str(registry) if registry else None,
            "missing_inputs": sorted(set(self.context.MISSING)),
            "warnings": self.context.WARNINGS,
            "offline": True,
            "publication": False,
        }
        (self.context.OUT / "research/render-manifest.json").write_text(
            json.dumps(report, indent=2, default=dict) + "\n"
        )
        print("\n".join(outputs))
        print("Warnings:", len(self.context.WARNINGS))
