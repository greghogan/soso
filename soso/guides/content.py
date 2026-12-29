from __future__ import annotations
from .model import components
import html, re
from learning_cues import icon
from provenance import validate_citation
from math_notation import protect_notation, restore_notation
from .notation import CIPHER_BLOCK, PROGRAM_BLOCK, CODE_INLINE


from .model import Figure, Chapter
from .sources import load_guide, source_rows


def describe_lesson(row, figures):
    record = {
        k: row[k]
        for k in ("id", "title", "chapter", "sources", "worksheet")
        if k in row
    }
    record["figures"] = [
        {k: f[k] for k in ("id", "caption", "alt", "web_path") if k in f}
        for f in figures
    ]
    record["has_answer"] = bool(row.get("answer"))
    return record


class Content:
    def __init__(self, context):
        self.context = context

    def e(self, s):
        return html.escape(str(s), quote=True)

    def as_list(self, x):
        return x if isinstance(x, list) else ([] if x is None else [x])

    def body(self, s):
        if (parts := CODE_INLINE.split(str(s)))[1:]:
            return "".join(
                self.body(part)
                if index % 2 == 0
                else '<code class="cipher-token">' + self.e(part) + "</code>"
                for index, part in enumerate(parts)
            )
        source, notation = protect_notation(str(s), "html")
        value = self.e(source)
        value = re.sub(
            r"&lt;cipher-token&gt;([+−.x]{1,12})&lt;/cipher-token&gt;",
            r'<code class="cipher-token">\1</code>',
            value,
        )
        for a, b in [
            ("&lt;i&gt;", "<em>"),
            ("&lt;/i&gt;", "</em>"),
            ("&lt;em&gt;", "<em>"),
            ("&lt;/em&gt;", "</em>"),
            ("&lt;b&gt;", "<strong>"),
            ("&lt;/b&gt;", "</strong>"),
            ("&lt;strong&gt;", "<strong>"),
            ("&lt;/strong&gt;", "</strong>"),
            ("&lt;br/&gt;", "<br>"),
            ("&lt;br&gt;", "<br>"),
        ]:
            value = value.replace(a, b)
        value = re.sub(
            r"(?<=[A-Za-z0-9Α-ω)])\^(-?\d+(?:/\d+)?)", r"<sup>\1</sup>", value
        )
        value = re.sub(r"\b([TQ])([hc])\b", r"\1<sub>\2</sub>", value)
        return restore_notation(value, notation)

    def program_rows(self, text):
        rows = text.strip("\n").split("\n")
        if not any(rows) or any(
            len(row) > 68 or any(not 32 <= ord(char) <= 126 for char in row)
            for row in rows
        ):
            raise ValueError(
                "Program block requires printable ASCII lines of at most 68 columns"
            )
        return rows

    def literal_tex(self, text):
        return "".join(r'\char"' + format(ord(char), "X") + r"\relax " for char in text)

    def cipher_rows(self, s):
        rows = s.strip("\n").split("\n")
        if any(not row.strip() or len(row) > 68 for row in rows):
            raise ValueError(
                "Cipher block requires nonempty rows of at most 68 characters"
            )
        return rows

    def paras(self, s):
        if isinstance(s, str) and (parts := PROGRAM_BLOCK.split(s))[1:]:
            return "".join(
                self.paras(chunk)
                if i % 2 == 0
                else '<pre class="cipher-block" tabindex="0" aria-label="Code example"><code>'
                + self.e("\n".join(self.program_rows(chunk)))
                + "</code></pre>"
                for i, chunk in enumerate(parts)
            )
        if isinstance(s, str) and (parts := CIPHER_BLOCK.split(s))[1:]:
            return "".join(
                self.paras(chunk)
                if i % 2 == 0
                else '<pre class="cipher-block" tabindex="0" aria-label="Cipher transcription"><code>'
                + self.e("\n".join(self.cipher_rows(chunk)))
                + "</code></pre>"
                for i, chunk in enumerate(parts)
            )
        if isinstance(s, list):
            return "".join(self.paras(p) for p in s)
        return "".join(
            "<p>" + self.body(p) + "</p>"
            for p in str(s or "").split("\n\n")
            if p.strip()
        )

    def panel_parts(self, p):
        if isinstance(p, dict):
            return (
                p.get("title", p.get("heading", "")),
                p.get("body", p.get("text", p.get("content", ""))),
                str(p.get("kind", "") or ""),
            )
        if isinstance(p, (list, tuple)):
            return (
                (p[0] if p else ""),
                (p[1] if len(p) > 1 else ""),
                (str(p[2]) if len(p) > 2 and p[2] else ""),
            )
        return "", str(p), ""

    def panel_kind(self, p):
        kind = str(p[2]).strip().lower() if len(p) > 2 and p[2] else ""
        if kind:
            return kind
        if str(p[0]).lower().startswith("worked"):
            return "worked"
        return ""

    def equations(self, d, index):
        if getattr(d, "layout", None) is not None:
            return d.layout.equations.get(index, [])
        return [
            eq for eq in d.get("display_equations", []) if eq["after_panel"] == index
        ]

    def panels(self, d):
        if getattr(d, "layout", None) is not None:
            return list(d.layout.panels)
        return [self.panel_parts(p) for p in d.get("panels", [])]

    def is_answer_panel(self, p):
        return bool(re.match(r"^(answers?|solutions?)(?:\b|:)", str(p[0]), re.I))

    def numbered_steps(self, p):
        heading = str(p[0]).lower()
        kind = self.panel_kind(p)
        if (
            kind == "steps"
            or heading
            in (
                "questions",
                "answers",
                "worked example: trial sequence",
            )
        ) and isinstance(p[1], list):
            return p[1]
        # Only the authored construction panels; decimal values are not list markers.
        if heading not in ("construction", "construction sequence") or not isinstance(
            p[1], str
        ):
            return []
        text = p[1].strip()
        matches = list(re.finditer(r"(?<!\S)(\d+)\.\s+", text))
        if (
            len(matches) < 2
            or matches[0].start() != 0
            or [int(m.group(1)) for m in matches] != list(range(1, len(matches) + 1))
        ):
            return []
        return [
            text[
                m.end() : matches[i + 1].start() if i + 1 < len(matches) else len(text)
            ].strip()
            for i, m in enumerate(matches)
        ]

    def numbered_or_paragraphs_html(self, value):
        if isinstance(value, list):
            return (
                "<ol>"
                + "".join("<li>" + self.body(item) + "</li>" for item in value)
                + "</ol>"
            )
        return self.paras(value)

    def panel_html(self, p):
        if self.is_answer_panel(p):
            answer = self.numbered_or_paragraphs_html(p[1])
            return (
                '<details class="answer-disclosure"><summary>Show '
                + self.body(str(p[0]).lower())
                + '</summary><div class="answer">'
                + answer
                + "</div></details>"
            )
        steps = self.numbered_steps(p)
        content = (
            '<ol class="construction-steps">'
            + "".join("<li>" + self.body(x) + "</li>" for x in steps)
            + "</ol>"
            if steps
            else self.paras(p[1])
        )
        kind = self.panel_kind(p)
        badges = {
            "safety": "Safety",
            "rule": "Rule check",
            "print": "3D-printing note",
            "theory": "Why it works",
        }
        head = (
            "<h4>"
            + (icon("worked") if kind == "worked" else "")
            + self.body(p[0])
            + "</h4>"
            if p[0]
            else ""
        )
        if kind == "worked":
            return '<div class="panel-card panel-worked">' + head + content + "</div>"
        if kind in badges:
            return (
                '<div class="panel-card panel-'
                + kind
                + '"><div class="panel-badge">'
                + badges[kind]
                + "</div>"
                + head
                + content
                + "</div>"
            )
        return head + content

    def source_ids(self, d):
        ids = []
        for v in components(d).sources:
            if isinstance(v, dict):
                sid = v.get("id", v.get("url", ""))
                self.context.REG.setdefault(sid, validate_citation(v))
            else:
                sid = str(v)
            if sid:
                ids.append(sid)
        return ids

    def source_rows(self, path):
        return source_rows(path)

    def load_sources(self):
        names = [
            "thermodynamics-source-registry.json",
            "source-registry.json",
            "thermodynamics-sources.json",
        ]
        candidates = [self.context.SRC / name for name in names] + [
            self.context.EVENT / "research" / name for name in names
        ]
        for p in candidates:
            if not p.exists():
                continue
            rows = self.source_rows(p)
            for entry in self.context.CONFIG.get("source_imports", []):
                imported = self.source_rows(self.context.SERIES / entry["file"])
                for sid in entry["ids"]:
                    if sid in rows:
                        raise ValueError(f"Duplicate source id {sid} in {p}")
                    rows[sid] = imported[sid]
            self.context.REG.update(
                (sid, validate_citation(row)) for sid, row in rows.items()
            )
            return p
        return None

    def load_guide(self, path):
        return load_guide(path, root=self.context.SERIES)

    def source_title(self, s):
        return s.get("title", s.get("name", s.get("url", s.get("id", "Source"))))

    def chapters(self, lessons):
        result = []
        for d in lessons:
            if not result or result[-1][0] != d["chapter"]:
                result.append(Chapter(d["chapter"], []))
            result[-1][1].append(d)
        return result

    def source_archive_url(self, source):
        url = source.get("archive_url")
        if url is None:
            return None
        match = (
            re.fullmatch(
                r"https://web[.]archive[.]org/web/[0-9]{14}/(https://[^\s]+)", url
            )
            if isinstance(url, str)
            else None
        )
        if not match or match.group(1) != source.get("url"):
            raise ValueError(
                "Archive URL must be a dated Wayback snapshot of the source URL"
            )
        return url

    def placed_after(self, f, index, heading):
        return Figure.follows(f, index, heading)
