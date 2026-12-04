from __future__ import annotations
from .model import components
from provenance import citation_detail
from urllib.parse import quote


class PrintBibliography:
    def source_link_tex(self, url, label):
        # These links sit inside formatted TeX arguments, where # still marks a parameter.
        # PDF URI actions take ASCII. Preserve existing URL escapes, delimiters and fragments.
        escaped = (
            quote(url, safe=":/?#[]@!$&'()*+,;=%")
            .replace("%", r"\%")
            .replace("#", r"\#")
        )
        return r"\href{" + escaped + "}{" + label + "}"

    def backmatter_tex(self, lessons):
        out = r"\clearpage\section{Reasoning for the questions}\begingroup\small" + "\n"
        for d in lessons:
            answer_panels = [
                p for p in self.content.panels(d) if self.content.is_answer_panel(p)
            ]
            if components(d).answer is None and not answer_panels:
                continue
            out += (
                "\\Needspace{75pt}\\hypertarget{answer:"
                + d["id"]
                + "}{}\\label{answer:"
                + d["id"]
                + "}\\subsubsection*{"
                + self.tx(d["title"])
                + "}\n"
            )
            return_link = (
                r"\hyperlink{lesson:"
                + d["id"]
                + r"}{Return to the lesson (page~\pageref*{lesson:"
                + d["id"]
                + r"}).}"
            )
            answer = components(d).answer
            if (
                isinstance(components(d).question, list)
                and isinstance(answer, list)
                and answer
                and not answer_panels
            ):
                out += self.numbered_tex(answer, " " + return_link)
                continue
            if answer is not None:
                out += self.para(answer)
            for p in answer_panels:
                out += self.panel_tex(p)
            out = out.rstrip() + " " + return_link + r"\par" + "\n"
        source_space = 215 if self.context.CONFIG.get("compact_print_sources") else 160
        out += (
            r"\endgroup\Needspace{"
            + str(source_space)
            + r"pt}\section{Sources and further reading}\begingroup\small\setlength{\parskip}{4pt}"
            + "\n"
        )
        columns = self.context.CONFIG.get("print_sources_in_columns", False)
        if columns:
            out += r"\begin{multicols}{2}" + "\n"
        wanted = set(sid for d in lessons for sid in self.content.source_ids(d))
        if any(self.context.REG.get(sid, {}).get("license_url") for sid in wanted):
            out += self.para(
                "Published photographs may be resized and re-encoded as high-quality JPEG; individual credits and changes below remain applicable."
            )
        for sid, s in self.context.REG.items():
            if sid not in wanted:
                continue
            url = s.get("url")
            title = self.tx(self.content.source_title(s))
            if url:
                title = self.source_link_tex(url, title)
            license_url = s.get("license_url")
            compact_credit = bool(
                license_url and self.context.CONFIG.get("compact_print_sources")
            )
            reserve = "60pt" if compact_credit or columns else "100pt"
            out += r"\Needspace{" + reserve + r"}"
            if columns:
                out += r"\noindent\begin{minipage}[t]{\linewidth}\raggedright "
            out += r"\textbf{" + title + r"}\label{source:" + self.tx(sid) + "}"
            if archive := self.content.source_archive_url(s):
                logo = self.art.pdf_asset(
                    {"path": self.context.SHARED / "internet-archive.svg"}
                )
                graphic = (
                    r"\raisebox{-.12ex}{\includegraphics[height=1.40ex]{"
                    + logo.as_posix()
                    + "}}"
                )
                out += r"\nobreak\hspace{.45em}" + self.source_link_tex(
                    archive, graphic
                )
            if compact_credit:
                out += r"\enspace" + self.source_link_tex(
                    license_url, "Image license terms"
                )
            out += r"\par" + "\n"
            supported = list(
                dict.fromkeys(
                    d["chapter"] for d in lessons if sid in self.content.source_ids(d)
                )
            )
            if not self.context.CONFIG.get("compact_print_sources"):
                out += self.para("Related chapters: " + "; ".join(supported) + ".")
            if citation_detail(s):
                out += self.para(citation_detail(s))
            if s.get("quotation"):
                out += r"\begin{quote}" + self.tx(s["quotation"]) + r"\end{quote}"
            if s.get("note"):
                out += self.para(s["note"])
            if license_url and not compact_credit:
                out += (
                    self.source_link_tex(license_url, "Image license terms.")
                    + r"\par"
                    + "\n"
                )
            if columns:
                out += r"\end{minipage}\par" + "\n"
            out += "\\smallskip\n"
        if columns:
            out += r"\end{multicols}" + "\n"
        return out + r"\endgroup" + "\n"
