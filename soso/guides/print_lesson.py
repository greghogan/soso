from __future__ import annotations
from .model import components


class PrintLesson:
    def extras_tex(self, d):
        body = components(d)
        out = self.para(body.paragraphs) if body.paragraphs else ""
        for key, values in body.lists:
            env = "enumerate" if key == "steps" else "itemize"
            out += (
                "\\begin{"
                + env
                + "}\n"
                + "".join("\\item " + self.tx(x) + "\n" for x in values)
                + "\\end{"
                + env
                + "}\n"
            )
        for t in body.tables:
            heads = t.get("headers", [])
            if t.get("compact") and heads:
                out += (
                    r"\par\smallskip\begingroup\renewcommand{\arraystretch}{1.18}\noindent\begin{tabularx}{\linewidth}{@{}"
                    + ("Y" * len(heads))
                    + r"@{}}\toprule"
                    + "\n"
                    + r"\rowcolor{Pale}"
                )
                out += (
                    " & ".join(r"\textbf{" + self.tx(h) + "}" for h in heads)
                    + r"\\\midrule"
                    + "\n"
                )
                out += "".join(
                    " & ".join(self.tx(str(cell)) for cell in row) + r"\\" + "\n"
                    for row in t.get("rows", [])
                )
                out += r"\bottomrule\end{tabularx}\endgroup\par\medskip" + "\n"
                continue
            # Narrative table cells reflow safely; all headers remain visible.
            for row in t.get("rows", []):
                out += "\\subhead{" + self.tx(row[0]) + "}\n"
                for n, cell in enumerate(row[1:], 1):
                    out += self.para(
                        (heads[n] + ": " if n < len(heads) else "") + str(cell)
                    )
        for key in ["equation", "note"]:
            if d.get(key):
                out += self.para(d[key])
        return out

    def paired_panel_count(self, d, figs):
        if not figs or figs[0].get("after_panel") is not None:
            return 0
        if figs[0]["path"].stem.startswith(("geometry-", "concept-")):
            return 0
        pp = self.content.panels(d)
        if not pp or self.content.is_answer_panel(pp[0]):
            return 0
        count = min(
            len(pp), d.get("paired_panels", 1)
        )  # Explicit atlas rows may pair several short panels.
        # Preserve explicit figure placements and keep answer material at the back.
        for index in range(count):
            if self.content.is_answer_panel(pp[index]):
                return index
            if any(self.content.placed_after(f, index, pp[index][0]) for f in figs[1:]):
                return index + 1
        return count

    def first_block_height(self, d, figs):
        count = self.paired_panel_count(d, figs)
        if count:
            return 275 if not figs[0]["path"].stem.startswith("concept-") else 300
        if not figs:
            return 135
        if d.get("compare_figures"):
            return 145
        if figs[0]["path"].stem.startswith(("geometry-", "concept-")):
            return 220
        p = self.art.pdf_asset(figs[0])
        import fitz

        with fitz.open(p) as doc:
            ratio = doc[0].rect.height / doc[0].rect.width
        width = 518 if figs[0]["path"].stem.startswith("geometry-") else 300
        return min(540, max(180, width * ratio + 105))

    def centered_figure(self, f):
        return (
            r"\par\smallskip\noindent\makebox[\linewidth][c]{"
            + self.figure_tex(f)
            + r"}\par\smallskip"
            + "\n"
        )

    def lesson_tex(self, d, figs, chapter_head=""):
        pp = self.content.panels(d)
        out = (
            "\\Needspace{"
            + str(round(self.first_block_height(d, figs) + (55 if chapter_head else 0)))
            + "pt}\n"
            + chapter_head
        )
        if d.get("print_page_start"):
            out = "\\clearpage\n" + out
        content_start = len(out)
        out += (
            "\\lesson{"
            + d["id"]
            + "}{"
            + self.tx(d["title"])
            + "}{"
            + self.tx(d.get("deck", ""))
            + "}\n"
        )
        remaining = list(figs)
        start = self.paired_panel_count(d, figs)
        if start:
            row_start = len(out)
            f = remaining.pop(0)
            concept = f["path"].stem.startswith("concept-")
            left, right = (
                (".31", ".65")
                if concept
                else ((".44", ".52") if d.get("paired_panels") else (".58", ".38"))
            )
            out += (
                r"\noindent\begin{minipage}[t]{"
                + left
                + r"\linewidth}\vspace{0pt}\centering"
                + "\n"
                + self.figure_tex(f, r"\linewidth")
                + r"\end{minipage}\hfill\begin{minipage}[t]{"
                + right
                + r"\linewidth}\vspace{0pt}\raggedright"
                + "\n"
            )
            out += (
                "".join(
                    self.panel_tex(p) + self.equations_tex(d, i)
                    for i, p in enumerate(pp[:start])
                )
                + r"\end{minipage}\par\medskip"
                + "\n"
            )
            row = out[row_start:]
            head = out[:row_start].split("\n", 1)[1]
            out = r"\measuredrow{0}{}{" + head + row + "}\n"
            for f in list(remaining):
                if any(
                    self.content.placed_after(f, index, pp[index][0])
                    for index in range(start)
                ):
                    out += self.centered_figure(f)
                    remaining.remove(f)
        elif remaining and remaining[0].get("after_panel") is None:
            if remaining[0]["path"].stem.startswith(("geometry-", "concept-")) and pp:
                start = (
                    1
                    if remaining[0]["path"].stem.startswith("concept-")
                    else min(2, len(pp))
                )
                out += "".join(
                    self.panel_tex(p) + self.equations_tex(d, i)
                    for i, p in enumerate(pp[:start])
                )
            out += self.centered_figure(remaining.pop(0))
        nonanswers = [
            i for i, p in enumerate(pp) if not self.content.is_answer_panel(p)
        ]
        for index in range(start, len(pp)):
            inline = next(
                (
                    f
                    for f in remaining
                    if f["path"].stem == "reflector-pattern"
                    and self.content.placed_after(f, index, pp[index][0])
                ),
                None,
            )
            if inline:
                # Keep the cut-pattern explanation beside its drawing, not one page apart.
                out += (
                    r"\Needspace{300pt}\noindent\begin{minipage}[t]{.47\linewidth}\vspace{0pt}\raggedright"
                    + "\n"
                    + self.panel_tex(pp[index])
                    + self.equations_tex(d, index)
                    + r"\end{minipage}\hfill\begin{minipage}[t]{.49\linewidth}\vspace{0pt}"
                    + "\n"
                    + self.figure_tex(inline, r"\linewidth")
                    + r"\end{minipage}\par\medskip"
                    + "\n"
                )
                remaining.remove(inline)
            elif not self.content.is_answer_panel(pp[index]):
                if components(d).question and index == nonanswers[-1]:
                    keep = min(
                        230,
                        max(
                            105,
                            65
                            + 13 * len(str(pp[index][1])) / 95
                            + 13 * len(str(components(d).question)) / 95,
                        ),
                    )
                    out += "\\Needspace{" + str(round(keep)) + "pt}\n"
                out += self.panel_tex(pp[index]) + self.equations_tex(d, index)
            attached = [
                f
                for f in remaining
                if self.content.placed_after(f, index, pp[index][0])
            ]
            if d.get("compare_figures") and len(attached) == 2:
                row = r"\subhead{" + self.tx(d["compare_figures"]) + r"}\noindent"
                row += r"\hfill".join(
                    self.figure_tex(dict(f, paired_print=True), r".485\linewidth")
                    for f in attached
                )
                out += r"\measuredrow{0}{}{" + row + r"\par}\smallskip" + "\n"
            else:
                out += "".join(self.centered_figure(f) for f in attached)
            for f in attached:
                remaining.remove(f)
        out += self.extras_tex(d)
        for f in remaining:
            out += self.centered_figure(f)
        if components(d).worksheet:
            w = components(d).worksheet
            out += (
                r"\par\smallskip\learningcue{try}{Use the printable worksheet} "
                + r"\hyperlink{worksheet:"
                + w["id"]
                + "}{"
                + self.tx(w["title"])
                + r" (page~\pageref*{worksheet:"
                + w["id"]
                + r"}).}\par"
                + "\n"
            )
        if question := components(d).question:
            out += "\\begin{thinkbox}\n"
            if isinstance(question, list):
                out += "\\checkquestion{}" + self.numbered_tex(question)
            else:
                out += "\\checkquestion{" + self.tx(question) + "}"
            out += (
                "\\nopagebreak\n{\\sffamily\\small\\hyperlink{answer:"
                + d["id"]
                + "}{See the explanation (page~\\pageref*{answer:"
                + d["id"]
                + "}).}}\\par\\end{thinkbox}\n"
            )
        if (
            not figs
            and len(pp) == 1
            and components(d).question
            and "<cipher>" in str(pp[0][1])
        ):
            # A short, standalone cipher needs its transcription and prompt on the same page.
            start = "\\clearpage\n" if d.get("print_page_start") else ""
            return (
                start
                + r"\measuredrow{"
                + ("70" if chapter_head else "0")
                + "}{"
                + chapter_head
                + "}{"
                + out[content_start:]
                + "}\n"
            )
        return out
