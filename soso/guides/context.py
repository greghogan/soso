"""Files, metadata, citations and diagnostics scoped to one renderer."""

import json
from pathlib import Path
from .model import GuideSpec

from build_paths import event_output
from raster_assets import external_masters


class GuideContext:
    def __init__(self, event: Path):
        self.EVENT = event.resolve()
        self.SERIES = self.EVENT.parents[2]
        self.SRC = self.EVENT / "source"
        self.SHARED = self.SERIES / "shared"
        self.OUT = event_output(self.EVENT)
        self.WEB = self.OUT / "web"
        self.BUILD = (self.SRC if self.OUT == self.EVENT else self.OUT) / "build"
        self.GENERATED_DIAGRAMS = self.BUILD / "generated-diagrams"
        self.EXTERNAL_FIGURES = external_masters(self.SERIES)
        config = self.CONFIG = json.loads((self.SRC / "guide-config.json").read_text())
        self.ATLAS_EVENT = (
            self.SERIES / config["atlas_event"]
            if config.get("atlas_event")
            else self.EVENT
        )
        self.EVENT_NAME = config["name"]
        self.EVENT_YEAR = str(config["year"])
        self.EVENT_DIVISION = config.get("division")
        registry = self.SERIES / "manifests/events.json"
        if registry.is_file():
            for row in json.loads(registry.read_text())["events"]:
                if (row["slug"], str(row["year"])) == (
                    self.EVENT.parent.name,
                    self.EVENT.name,
                ):
                    if self.EVENT_DIVISION and self.EVENT_DIVISION != row["division"]:
                        raise ValueError(
                            f"Guide and registry divisions disagree for {self.EVENT}"
                        )
                    self.EVENT_DIVISION = row["division"]
                    break
        if self.EVENT_YEAR != self.EVENT.name or self.EVENT_DIVISION not in ("B", "C"):
            raise ValueError(f"Invalid guide year or division in {self.SRC}")
        self.SPECS = GuideSpec.parse_all(config["guides"])
        self.WARNINGS = []
        self.MISSING = []
        self.REG = {}
        self.RECORDS = []
