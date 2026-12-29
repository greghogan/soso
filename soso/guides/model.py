"""Structured, non-destructive adapters for canonical guide records."""

from __future__ import annotations
from typing import NamedTuple
from dataclasses import dataclass
import re


class Panel(NamedTuple):
    title: str
    body: object
    kind: str = ""


class Chapter(NamedTuple):
    title: str
    lessons: list


from collections.abc import Mapping
from types import MappingProxyType


def immutable(*args, **kwargs):
    raise TypeError("Guide records are immutable")


# Keep JSON encoder compatibility, including authored extension fields.
class FrozenList(list):
    __setitem__ = __delitem__ = __iadd__ = __imul__ = immutable
    append = clear = extend = insert = pop = remove = reverse = sort = immutable


class FrozenDict(dict):
    __setitem__ = __delitem__ = __ior__ = immutable
    clear = pop = popitem = setdefault = update = immutable


def freeze(value):
    if isinstance(value, (FrozenList, FrozenDict)):
        return value
    if isinstance(value, list):
        return FrozenList(map(freeze, value))
    if isinstance(value, dict):
        return FrozenDict((key, freeze(v)) for key, v in value.items())
    return value


class Record(Mapping):
    """A read-only record with preserved extension fields."""

    __slots__ = ("_data",)

    def __init__(self, data):
        self._data = MappingProxyType(freeze(dict(data)))

    def __getitem__(self, name):
        return self._data[name]

    def __iter__(self):
        return iter(self._data)

    def __len__(self):
        return len(self._data)


class Identified(Record):
    @property
    def id(self) -> str:
        return self["id"]

    @property
    def title(self) -> str:
        return self["title"]


class Equation(Record):
    @property
    def after_panel(self) -> int:
        return self["after_panel"]

    @property
    def tex(self) -> str:
        return self["tex"]

    @property
    def mathml(self) -> str:
        return self["mathml"]


class Worksheet(Identified):
    def __init__(self, data):
        super().__init__(data)
        if (
            not re.fullmatch("[A-Za-z0-9_-]+", self.get("id", ""))
            or not self.get("title")
            or not self.get("purpose")
        ):
            raise ValueError("Worksheet needs a stable ID, title and purpose")
        if not isinstance(self.get("sections"), list):
            raise ValueError(f"Missing worksheet sections for {self['id']}")
        for part in self["sections"]:
            if part["kind"] == "table":
                columns = part["columns"]
                if (
                    not columns
                    or len(part.get("widths", columns)) != len(columns)
                    or part["rows"] < 1
                ):
                    raise ValueError(f"Invalid worksheet grid for {self['id']}")
            elif part["kind"] == "fields":
                if any(
                    not v.get("label") or v.get("lines", 1) < 1 for v in part["fields"]
                ):
                    raise ValueError(f"Invalid worksheet fields for {self['id']}")
            else:
                raise ValueError(f"Unsupported worksheet section in {self['id']}")


class Figure(Record):
    @property
    def caption(self) -> str:
        return self.get("caption", "")

    @property
    def alt(self) -> str:
        return self.get("alt", "")

    def follows(self, index, heading):
        value = self.get("after_panel")
        return value == index or (isinstance(value, str) and value == heading)


@dataclass(frozen=True)
class Components:
    paragraphs: object
    lists: tuple
    tables: tuple
    question: object
    answer: object
    sources: tuple
    worksheet: Worksheet | None

    @classmethod
    def read(cls, row):
        def sequence(name):
            v = row.get(name)
            return v if isinstance(v, list) else ([] if v is None else [v])

        return cls(
            freeze(row.get("body")),
            tuple(
                (key, freeze(row[key]))
                for key in ("items", "bullets", "steps")
                if row.get(key)
            ),
            tuple(
                freeze(t)
                for key in ("table", "tables")
                for t in sequence(key)
                if isinstance(t, dict)
            ),
            freeze(row.get("question")),
            freeze(row.get("answer")),
            tuple(map(freeze, sequence("sources"))),
            row.get("worksheet"),
        )


def components(row):
    return row.components if isinstance(row, Lesson) else Components.read(row)


class Lesson(Identified):
    layout: Layout | None

    def __init__(self, fields, layout=None):
        self.layout = layout
        fields = dict(fields)
        if fields.get("worksheet"):
            fields["worksheet"] = Worksheet(fields["worksheet"])
        super().__init__(fields)
        self.components = Components.read(self)
        for key in ("id", "title"):
            if not isinstance(self.get(key), str) or not self[key].strip():
                raise ValueError(f"Invalid lesson {key}")
        if not isinstance(self.get("panels", []), list):
            raise ValueError(f"Invalid panels in {self['id']}")
        for eq in self.get("display_equations", []):
            if (
                not eq.get("mathml")
                or not eq.get("tex")
                or not 0 <= eq["after_panel"] < len(self.get("panels", []))
            ):
                raise ValueError(f"Invalid display equation in {self['id']}")


@dataclass(frozen=True)
class Layout:
    panels: tuple
    equations: dict
    figures: tuple

    @classmethod
    def prepare(cls, lesson, content, art):
        panels = tuple(
            Panel(*map(freeze, content.panel_parts(p)))
            for p in lesson.get("panels", [])
        )
        equations: dict[int, list[Equation]] = {}
        for eq in lesson.get("display_equations", []):
            equation = Equation(eq)
            equations.setdefault(equation.after_panel, []).append(equation)
        return cls(
            panels,
            freeze(equations),
            tuple(Figure(f) for f in art.normalize_figures(lesson)),
        )


class Guide(NamedTuple):
    kind: str
    title: str
    description: str
    lessons: list[Lesson]
    figures: dict[str, list[Figure]]

    @classmethod
    def prepare(cls, kind, title, description, rows, content, art):
        lessons = []
        for row in rows:
            fields = dict(row)
            layout = Layout.prepare(fields, content, art)
            lessons.append(Lesson(fields, layout))
        sheets = [row["worksheet"]["id"] for row in lessons if row.get("worksheet")]
        if len(set(sheets)) != len(sheets) or len(
            {row["id"] for row in lessons}
        ) != len(lessons):
            raise ValueError(f"Duplicate lesson or worksheet in {title}")
        return cls(
            kind,
            title,
            description,
            freeze(lessons),
            freeze({d["id"]: list(d.layout.figures) for d in lessons if d.layout}),
        )


class GuideSpec(NamedTuple):
    kind: str
    source: str
    title: str
    description: str

    @classmethod
    def parse_all(cls, records):
        if not records or any(
            not isinstance(row, list)
            or len(row) != 4
            or not all(isinstance(s, str) and s.strip() for s in row)
            for row in records
        ):
            raise ValueError("Expected guide kind, source, title and description")
        specs = [cls(*row) for row in records]
        if len({s.kind for s in specs}) != len(specs) or any(
            not re.fullmatch(r"[a-z][a-z0-9-]*", s.kind)
            or s.source.startswith("/")
            or ".." in s.source.split("/")
            for s in specs
        ):
            raise ValueError("Invalid guide identifier or source")
        return specs
