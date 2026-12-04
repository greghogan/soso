from __future__ import annotations
from .model import components
from learning_cues import icon
from .worksheets import worksheet_html


class WebLesson:
    def equations_html(self, d, index):
        return "".join(
            '<div class="display-equation"><math xmlns="http://www.w3.org/1998/Math/MathML" display="block">'
            + x["mathml"]
            + "</math></div>"
            for x in self.content.equations(d, index)
        )

    def lesson_html(self, d, figs):
        out = (
            '<article class="lesson" id="'
            + self.content.e(d["id"])
            + '"><h3>'
            + self.content.body(d["title"])
            + "</h3>"
        )
        if d.get("deck"):
            out += '<p class="deck">' + self.content.body(d["deck"]) + "</p>"
        pp = self.content.panels(d)
        remaining = list(figs)
        start = 0
        if (
            remaining
            and not remaining[0]["wide"]
            and pp
            and remaining[0].get("after_panel") is None
        ):
            start = min(len(pp), d.get("paired_panels", 1))
            paired = "".join(
                self.content.panel_html(p) + self.equations_html(d, i)
                for i, p in enumerate(pp[:start])
            )
            out += (
                '<div class="split">'
                + self.figure_html(remaining.pop(0))
                + "<div>"
                + paired
                + "</div></div>"
            )
            for f in list(remaining):
                if self.content.placed_after(f, 0, pp[0][0]):
                    out += self.figure_html(f)
                    remaining.remove(f)
        elif (
            remaining
            and remaining[0]["wide"]
            and remaining[0].get("after_panel") is None
        ):
            out += self.figure_html(remaining.pop(0))
        for index in range(start, len(pp)):
            out += self.content.panel_html(pp[index]) + self.equations_html(d, index)
            attached = [
                f
                for f in remaining
                if self.content.placed_after(f, index, pp[index][0])
            ]
            if d.get("compare_figures") and len(attached) == 2:
                out += (
                    "<h4>"
                    + self.content.body(d["compare_figures"])
                    + '</h4><div class="figure-comparison">'
                    + "".join(self.figure_html(f) for f in attached)
                    + "</div>"
                )
            else:
                out += "".join(self.figure_html(f) for f in attached)
            for f in attached:
                remaining.remove(f)
        out += self.extras_html(d) + "".join(self.figure_html(f) for f in remaining)
        if question := components(d).question:
            format_check = (
                self.content.numbered_or_paragraphs_html
                if isinstance(question, list)
                else self.content.paras
            )
            out += (
                '<div class="self-check"><div class="label">'
                + icon("think")
                + "Think it through</div>"
                + format_check(question)
            )
            if components(d).answer is not None:
                out += (
                    '<details><summary>Show the reasoning</summary><div class="answer">'
                    + format_check(components(d).answer)
                    + "</div></details>"
                )
            out += "</div>"
        if model := d.get("model"):
            out += (
                '<p class="model-link"><a href="'
                + self.content.e(model["path"])
                + '">'
                + self.content.body(model["label"])
                + "</a></p>"
            )
        if d["id"] in [
            "thermo-build-geometry",
            "thermo-build-cup",
            "thermo-build-reflector",
        ]:
            out += '<p class="model-link"><a href="interactives/geometry.html">Try the geometry explorer: change the apparatus dimensions and inspect cup access.</a></p>'
        if d["id"] in ["thermo-build-energy", "thermo-capacity", "thermo-transfer"]:
            out += '<p class="model-link"><a href="interactives/heat-flow.html">Try the heat-flow explorer: change one assumption and compare the temperature response.</a></p>'
        if components(d).worksheet:
            out += worksheet_html(components(d).worksheet)
        for source, label in [
            ("S-FORM", "Kit Modification Form · required for covered kits"),
            ("EV-FORM", "Kit Modification Form · required for covered kits"),
            (
                "MP-TEMPLATE",
                "Required submission · official Action Sequence List template",
            ),
        ]:
            if (
                source in self.content.source_ids(d)
                and source in self.context.REG
                and d["id"] in ("evc-kits", "scr-kit", "mpc-asl")
            ):
                out += (
                    '<p class="sheet-tools"><a href="'
                    + self.content.e(self.context.REG[source]["url"])
                    + '">'
                    + label
                    + " ↗</a></p>"
                )
        return out + self.reference_html(d) + "</article>"
