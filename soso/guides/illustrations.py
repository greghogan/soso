from __future__ import annotations
import os, shutil, subprocess
from pathlib import Path
from web_figures import dimensions
from raster_assets import decoded_asset, print_raster
from provenance import hydrate_photo


class Illustrations:
    def __init__(self,context,content):
        self.context=context
        self.content=content

    def resolve_asset(self, name, asset_event=None):
        if asset_event is None:
            asset_event = self.context.EVENT
        p = Path(str(name))
        choices = (
            [p]
            if p.is_absolute()
            else [
                asset_event / p,
                asset_event / "assets/diagrams" / p,
                asset_event / "assets" / p,
                self.context.GENERATED_DIAGRAMS / p.name,
                asset_event / "source" / p,
                self.context.WEB / p,
            ]
        )
        for candidate in choices:
            resolved = candidate.resolve()
            if resolved.is_file():
                return resolved
            if (
                resolved.is_relative_to(self.context.SERIES)
                and resolved.relative_to(self.context.SERIES).as_posix()
                in self.context.EXTERNAL_FIGURES
            ):
                return resolved
        self.context.MISSING.append("figure: " + str(name))
        return None

    def normalize_figures(self, d):
        out = []
        values = self.content.as_list(d.get("figure")) + self.content.as_list(d.get("figures"))
        for value in values:
            f = {"file": value} if isinstance(value, str) else dict(value)
            name = f.get("file", f.get("path", f.get("src")))
            if not name:
                continue
            asset_event = d.get("_asset_event", self.context.EVENT)
            path = self.resolve_asset(name, asset_event)
            if not path:
                continue
            cap = f.get("caption", f.get("description", ""))
            f.update(
                path=path,
                caption=cap,
                alt=f.get("alt", cap or "Diagram supporting " + d["title"]),
            )
            if f.get("source_id"):
                sid = f["source_id"]
                credit = hydrate_photo({"source_id": sid, "path": path}, asset_event)
                f["caption"] = (cap + " " + credit["credit"] + ".").strip()
                self.context.REG[sid] = {
                    "id": sid,
                    "title": credit["source_title"],
                    "url": credit["description_url"],
                    "note": credit["credit"] + ". Changes: " + credit["source_changes"],
                    "license_url": credit["license_url"],
                }
                if sid not in self.content.as_list(d.get("sources")):
                    d["sources"] = self.content.as_list(d.get("sources")) + [sid]
            f["wide"] = bool(
                float(f.get("width_pt", 240)) > 280
                or f.get("full_width")
                or f.get("layout") in ["wide", "full", "full-width"]
                or any(
                    w in path.stem
                    for w in [
                        "geometry",
                        "apparatus",
                        "removal",
                        "assembly",
                        "cut-list",
                    ]
                )
            )
            f["web_path"] = self.web_asset(path)
            if f.get("overlay"):
                overlay = self.resolve_asset(f["overlay"], asset_event)
                if not overlay:
                    continue
                # Keep a single, freely inspectable original. The annotation layer
                # scales with the full field in the guide, viewer and PDF.
                if overlay.suffix != ".svg" or overlay.stem == path.stem:
                    raise ValueError(
                        "An annotation needs its own SVG file: " + str(overlay)
                    )
                w, h = dimensions(self.context.WEB / f["web_path"])
                ow, oh = dimensions(overlay)
                if min(w, h, ow, oh) <= 0 or w * oh != ow * h:
                    raise ValueError(
                        "Overlay and image aspect ratios differ: " + str(overlay)
                    )
                f.update(overlay_path=overlay, web_overlay=self.web_asset(overlay))
            out.append(f)
        return out

    def web_asset(self, path):
        target = self.context.WEB / "assets/diagrams"
        target.mkdir(parents=True, exist_ok=True)
        if path.suffix.lower() == ".pdf":
            svg = path.with_suffix(".svg")
            if svg.exists():
                path = svg
            else:
                import fitz

                dest = target / (path.stem + ".svg")
                doc = fitz.open(path)
                dest.write_text(doc[0].get_svg_image(text_as_path=True))
                return dest.relative_to(self.context.WEB).as_posix()
        original = path
        path = decoded_asset(path, self.context.BUILD / "decoded-assets", web=True)
        dest = target / (original.stem + path.suffix)
        if path.resolve() != dest.resolve():
            shutil.copy2(path, dest)
        return dest.relative_to(self.context.WEB).as_posix()

    def pdf_asset(self, f):
        p = decoded_asset(f["path"], self.context.BUILD / "decoded-assets")
        if p.suffix.lower() == ".webp":
            from PIL import Image

            dest = self.context.BUILD / "figure-pdfs" / (p.stem + ".png")
            dest.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(p) as im:
                im.save(dest)
            return dest
        if p.suffix.lower() != ".svg":
            return print_raster(
                p, self.context.BUILD / "figure-pdfs", f.get("print_max_edge_px")
            )
        sibling = p.with_suffix(".pdf")
        if sibling.exists() and sibling.stat().st_mtime >= p.stat().st_mtime:
            return sibling
        converter = os.environ.get("SVG_PDF_CONVERTER", "rsvg-convert")
        if converter not in ("inkscape", "rsvg-convert"):
            raise ValueError("Unsupported SVG_PDF_CONVERTER: " + converter)
        dest = self.context.BUILD / "figure-pdfs" / converter / (p.stem + ".pdf")
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists() and dest.stat().st_mtime >= p.stat().st_mtime:
            return dest
        env = os.environ.copy()
        cache = self.context.BUILD / (converter + "-cache")
        cache.mkdir(parents=True, exist_ok=True)
        env.update(
            HOME=str(cache), XDG_CACHE_HOME=str(cache), XDG_CONFIG_HOME=str(cache)
        )
        command = (
            [converter, "--format=pdf", "--output=" + str(dest), str(p)]
            if converter == "rsvg-convert"
            else [
                converter,
                str(p),
                "--export-type=pdf",
                "--export-text-to-path",
                "--export-filename=" + str(dest),
            ]
        )
        r = subprocess.run(command, env=env, capture_output=True, text=True)
        if r.returncode or not dest.exists():
            raise RuntimeError("SVG-to-PDF failed for " + str(p) + "\n" + r.stderr)
        return dest
