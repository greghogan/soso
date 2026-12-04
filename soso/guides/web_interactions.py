from __future__ import annotations
import json, shutil
from identification_practice import practice_records
from provenance import (
    atlas as load_atlas,
    supplemental as load_supplemental,
)


class WebInteractions:
    def interactive_links(self, kind):
        if self.context.CONFIG.get("model_section"):
            return (
                (self.context.SRC / self.context.CONFIG["model_section"])
                .read_text()
                .strip()
            )
        cards = "".join(
            "<article><h3>"
            + self.content.e(m["title"])
            + "</h3><p>"
            + self.content.e(m["description"])
            + '</p><a class="action-link" href="'
            + self.content.e(m["path"])
            + '">Open '
            + self.content.e(m["title"])
            + "</a></article>"
            for m in self.context.CONFIG.get("models", [])
        )
        return (
            '<section class="explorers" id="explorers"><h2>Explore and practice</h2><div class="explorer-grid">'
            + cards
            + "</div></section>"
            if cards
            else ""
        )

    def render_interactive_identity(self, page):
        replacements = {
            "{{event_name}}": self.context.EVENT_NAME,
            "{{rules_reference}}": self.context.CONFIG.get(
                "interactive_rules_reference"
            ),
            "{{rules_checked}}": self.context.CONFIG.get("interactive_rules_checked"),
        }
        markup = page.read_text()
        for token, value in replacements.items():
            if token in markup:
                if not value:
                    raise ValueError(f"Missing identity field {token} in {page}")
                markup = markup.replace(token, self.content.e(value))
        page.write_text(markup)

    def prepare_interactive_assets(self):
        if self.context.CONFIG:
            for path in self.content.as_list(
                self.context.CONFIG.get(
                    "interactive_runtime", "source/interactives/runtime"
                )
            ):
                runtime = self.context.EVENT / path
                if runtime.is_file():
                    directory = self.context.WEB / "interactives"
                    directory.mkdir(exist_ok=True, parents=True)
                    shutil.copy2(runtime, directory / runtime.name)
                elif "interactive_runtime" in self.context.CONFIG or runtime.exists():
                    shutil.copytree(
                        runtime, self.context.WEB / "interactives", dirs_exist_ok=True
                    )
            if (self.context.WEB / "interactives").is_dir():
                for page in (self.context.WEB / "interactives").rglob("*.html"):
                    self.render_interactive_identity(page)
            for name in self.context.CONFIG.get("interactive_assets", []):
                path = self.art.resolve_asset(name)
                if path:
                    self.art.web_asset(path)
            if self.context.CONFIG.get("atlas"):
                rows = load_atlas(
                    self.context.ATLAS_EVENT, self.context.CONFIG["atlas"]
                )["organisms"]
                photos = (
                    load_supplemental(
                        self.context.ATLAS_EVENT,
                        self.context.CONFIG["supplemental_images"],
                    )
                    if self.context.CONFIG.get("supplemental_images")
                    else []
                )
                records = practice_records(rows, photos)
                page = self.context.WEB / "interactives/practice.html"
                if page.exists():
                    images = []
                    for index, record in enumerate(records):
                        src = "../" + self.art.web_asset(
                            self.context.ATLAS_EVENT / record.pop("image")
                        )
                        images.append(f'<img src="{self.content.e(src)}" alt="">')
                        record["image_index"] = index
                    inventory = json.dumps(records).replace("</", "<\\/")
                    markup = page.read_text().replace(
                        "@@PRACTICE_IMAGES@@", "".join(images)
                    )
                    page.write_text(markup.replace("@@ORGANISMS@@", inventory))
            return
