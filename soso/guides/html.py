from __future__ import annotations
from .templates import template
from opening_plate import opening_plate, plate_html
from web_figures import size_images


from .web_elements import WebElements
from .web_interactions import WebInteractions
from .web_lesson import WebLesson
from .web_sources import WebSources


class HTMLRenderer(WebElements, WebInteractions, WebLesson, WebSources):
    def __init__(self, context, content, art):
        self.context = context
        self.content = content
        self.art = art

    def page_start(self, title, kind=None, description=""):
        guide_links = "".join(
            '<a href="'
            + self.content.e(key)
            + '-guide.html"'
            + (' aria-current="page"' if key == kind else "")
            + ">"
            + self.content.e(key.title())
            + "</a>"
            for key, _, _, _ in self.context.SPECS
        )
        toggle = (
            '<button class="navtoggle" id="navtoggle" aria-expanded="false" aria-controls="contents">Contents</button>'
            if kind
            else ""
        )
        return (
            template("header.html")
            .substitute(
                title=self.content.e(title),
                description=self.content.e(description),
                event=self.content.e(self.context.EVENT_NAME),
                year=self.content.e(self.context.EVENT_YEAR),
                division=self.content.e(self.context.EVENT_DIVISION),
                toggle=toggle,
                links=guide_links,
            )
            .rstrip()
        )

    def render_web(self, kind, title, description, lessons, figmap):
        models = self.interactive_links(kind)
        nav = '<a href="#introduction">About this guide</a>' + (
            '<a href="#explorers">Interactive models</a>' if models else ""
        )
        start = self.page_start(title, kind, description)
        comparison = ""
        if kind == "study" and self.context.CONFIG.get("field_comparisons"):
            from field_comparison import comparison_html

            files = [
                self.context.SRC / path
                for path in self.context.CONFIG["field_comparisons"]
            ]
            comparison = comparison_html(
                files, figmap, self.context.WEB, self.context.SHARED
            )
            start = start.replace(
                "</head>",
                '<link rel="stylesheet" href="field_comparison.css"><script defer src="field_comparison.js"></script></head>',
            )
            nav += '<a id="field-jump" href="#field-comparison" hidden>Compare the photos</a>'
        companion = "build" if kind == "study" else "study"
        companion_link = (
            '<a href="'
            + companion
            + '-guide.html">Open the companion '
            + companion
            + " guide</a>"
            if any(spec[0] == companion for spec in self.context.SPECS)
            else ""
        )
        for chapter, ds in self.content.chapters(lessons):
            nav += (
                "<details open><summary>"
                + self.content.e(chapter)
                + "</summary>"
                + "".join(
                    '<a class="lesson-link" href="#'
                    + self.content.e(d["id"])
                    + '">'
                    + self.content.e(d["title"])
                    + "</a>"
                    for d in ds
                )
                + "</details>"
            )
        nav += '<a href="#sources">Sources and further reading</a>'
        out = template("reader.html").substitute(
            start=start,
            nav=nav,
            division=self.content.e(self.context.EVENT_DIVISION),
            year=self.content.e(self.context.EVENT_YEAR),
            event=self.content.e(self.context.EVENT_NAME),
            title=self.content.e(title),
            description=self.content.e(description),
            kind=kind,
            label=self.content.e(title.lower()),
            companion=companion_link,
        )
        worksheets = [d["worksheet"] for d in lessons if d.get("worksheet")]
        if worksheets:
            out += (
                '<details class="sheet-menu"><summary>Printable worksheets ('
                + str(len(worksheets))
                + ")</summary>"
                + "".join(
                    '<p><a href="#worksheet-'
                    + self.content.e(w["id"])
                    + '">'
                    + self.content.e(w["title"])
                    + "</a> · "
                    + self.content.e(w.get("status", "Practice sheet"))
                    + "</p>"
                    for w in worksheets
                )
                + "</details>"
            )
        plate = opening_plate(lessons, self.context.EVENT)
        if plate:
            out = out.replace(
                '<p class="guide-use">',
                plate_html(plate, self.art.web_asset(plate["path"]))
                + '<p class="guide-use">',
                1,
            )
        out += comparison
        for i, (chapter, ds) in enumerate(self.content.chapters(lessons)):
            out += (
                '<section class="chapter" id="chapter-'
                + str(i)
                + '"><h2>'
                + self.content.e(chapter)
                + "</h2>"
                + "".join(self.lesson_html(d, figmap[d["id"]]) for d in ds)
                + "</section>"
            )
        footer = (
            "Independent learning and construction guidance. A diagram or model is not a safety, performance, or rules-compliance certificate."
            if any(spec[0] == "build" for spec in self.context.SPECS)
            else "Independent learning guidance."
        )
        out += (
            models
            + self.sources_html(lessons)
            + '<footer class="footer">'
            + self.content.e(self.context.EVENT_NAME)
            + " · "
            + self.content.e(self.context.EVENT_YEAR)
            + ". "
            + footer
            + '</footer></main></div><script src="guide.js"></script></body></html>'
        )
        path = self.context.WEB / (kind + "-guide.html")
        path.write_text(size_images(out, self.context.WEB))
        return path

    def render_landing(self, available):
        heading = self.content.e(
            self.context.CONFIG.get("landing_heading", self.context.EVENT_NAME)
        ).replace("\n", "<br>")
        title = available[0][1] if len(available) == 1 else "Study and build guides"
        model_section = self.interactive_links("landing")
        summary = (
            "Offline "
            + self.context.EVENT_NAME
            + " "
            + self.context.EVENT_YEAR
            + " "
            + title.lower()
            + (" with interactive practice." if model_section else ".")
        )
        out = (
            self.page_start(title, description=summary)
            + '<main id="main" class="landing"><section class="guide-heading"><p class="eyebrow">Science Olympiad · Division '
            + self.content.e(self.context.EVENT_DIVISION)
            + " · "
            + self.content.e(self.context.EVENT_YEAR)
            + "</p><h1>"
            + heading
            + '</h1><p class="lead">'
            + self.content.e(
                self.context.CONFIG.get(
                    "introduction", "Read the guide and try the activities."
                )
            )
            + '</p></section><section class="guide-cards" aria-label="Choose a guide">'
        )
        for kind, title, description, count in available:
            out += (
                '<article><p class="eyebrow">'
                + str(count)
                + " lessons</p><h2>"
                + self.content.e(title)
                + "</h2><p>"
                + self.content.e(description)
                + '</p><a class="action-link" href="'
                + kind
                + '-guide.html">Open the '
                + self.content.e(title.lower())
                + '</a><p><a href="../'
                + kind
                + '-guide.pdf">Printable PDF</a></p></article>'
            )
        out += (
            "</section>"
            + model_section
            + '<footer class="footer">Everything needed to read and explore is included locally. External source links are optional further reading. Use the official '
            + self.content.e(self.context.EVENT_YEAR)
            + " rules and tournament clarifications alongside these independent guides.</footer></main></body></html>"
        )
        (self.context.WEB / "index.html").write_text(out)
