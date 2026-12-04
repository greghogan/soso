"""Render authored printable worksheet structures; never parse pipes or blanks."""

import html
from . import forms


def worksheet_tex(w, tx):
    out = (
        r"\clearpage\hypertarget{worksheet:"
        + w["id"]
        + r"}{}\label{worksheet:"
        + w["id"]
        + r"}\section*{"
        + tx(w["title"])
        + r"}\phantomsection\addcontentsline{toc}{section}{"
        + tx(w["title"])
        + "}\n"
    )
    if "paragraph_gap_pt" in w:
        out += (
            r"\begingroup\setlength{\parskip}{"
            + str(w["paragraph_gap_pt"])
            + r"pt}"
            + "\n"
        )
    if w.get("half_sheet"):
        out += (
            r"\thispagestyle{empty}\begin{tikzpicture}[remember picture,overlay]\draw[dashed] (current page.west) -- (current page.east);\end{tikzpicture}"
            + "\n"
        )
    else:
        out += r"\textbf{" + tx(w.get("status", "Practice sheet")) + r"}\quad "
        out += tx(w["purpose"]) + "\n\n"
    for section in w["sections"]:
        if section["title"]:
            out += r"\subhead{" + tx(section["title"]) + "}\n"
        if section["kind"] == "fields":
            for field in section["fields"]:
                lines = field.get("lines", 1)
                out += (
                    r"{\sffamily\small " + tx(field["label"]) + r"}\par\nobreak" + "\n"
                )
                for _ in range(lines):
                    out += (
                        r"\vspace{14pt}\noindent\rule{\linewidth}{.25pt}\par\vspace{5pt}"
                        + "\n"
                    )
        elif section["kind"] == "table":
            heads = section["columns"]
            cols = section.get("widths", [1 / len(heads)] * len(heads))
            spec = "|".join(
                r">{\RaggedRight\arraybackslash}p{\dimexpr "
                + str(round(x, 5))
                + r"\linewidth-6pt\relax}"
                for x in cols
            )
            out += (
                r"\begingroup\small\setlength{\tabcolsep}{3pt}\begin{tabular}{@{}"
                + spec
                + r"@{}}\toprule"
                + "\n"
            )
            out += (
                " & ".join(
                    r"\textbf{"
                    + (tx(x).replace(" (", r"\newline (") if cols[i] < 0.25 else tx(x))
                    + "}"
                    for i, x in enumerate(heads)
                )
                + r"\\\midrule"
                + "\n"
            )
            for _ in range(section["rows"]):
                out += (
                    r"\rule{0pt}{"
                    + str(section.get("row_height_pt", 28))
                    + r"pt}"
                    + " & " * (len(heads) - 1)
                    + r"\\\hline"
                    + "\n"
                )
            out += r"\end{tabular}\endgroup\par\medskip" + "\n"
    if "paragraph_gap_pt" in w:
        out += r"\par\endgroup" + "\n"
    if w.get("half_sheet"):
        out += (
            r"\vspace*{3in}\par\textbf{"
            + tx(w["status"])
            + r"}\quad "
            + tx(w["purpose"])
            + "\n"
        )
    return out


def worksheet_html(w):
    esc = html.escape
    out = (
        '<section class="printable-worksheet" id="worksheet-'
        + esc(w["id"])
        + '"><h3>'
        + esc(w["title"])
        + "</h3><p>"
        + esc(w["purpose"])
        + "</p>"
    )
    label = esc(w.get("status", "Practice sheet"))
    out += f'<div class="sheet-tools"><strong>{label}</strong><!--sheet:{esc(w["id"])}--></div>'
    for s in w["sections"]:
        if s["title"]:
            out += "<h4>" + esc(s["title"]) + "</h4>"
        if s["kind"] == "fields":
            for f in s["fields"]:
                out += (
                    '<div style="break-inside:avoid"><p>'
                    + esc(f["label"])
                    + "</p>"
                    + "".join(
                        '<div style="height:1.7em;border-bottom:1px solid #b8ccd1"></div>'
                        for _ in range(f.get("lines", 1))
                    )
                    + "</div>"
                )
        else:
            out += (
                '<div class="table-wrap"><table><thead><tr>'
                + "".join('<th scope="col">' + esc(x) + "</th>" for x in s["columns"])
                + "</tr></thead><tbody>"
            )
            out += (
                "".join(
                    "<tr>"
                    + "".join(
                        '<td style="height:2.2em;border:1px solid #b8ccd1"></td>'
                        for x in s["columns"]
                    )
                    + "</tr>"
                    for _ in range(s["rows"])
                )
                + "</tbody></table></div>"
            )
    return out + "</section>"


def attach_prints(page, slug, *, generated, items):
    """Export one-page handouts, leaving the guide and its page numbers intact."""
    import re

    text = page.read_text()
    expected={item["id"]:item for item in items}
    if re.findall(r"<!--sheet:([a-zA-Z0-9_-]+)-->", text)!=list(expected):
        raise ValueError(f"Worksheet inventory disagrees with {page}")
    if "<!--sheet:" not in text:
        return
    import fitz

    folder = page.parent / "worksheets"
    folder.mkdir(exist_ok=True)
    with fitz.open(generated) as doc:
        if len(doc) != len(re.findall(r"<!--sheet:", text)):
            raise ValueError(f"Worksheet page overflow for {slug}")
        destinations = doc.resolve_names()

        def link(match):
            key = match[1]
            item=expected[key]
            index = destinations[item["destination"]]["page"]
            if not 0 <= index < len(doc):
                raise ValueError(f"Invalid worksheet destination for {slug}/{key}")
            filename = item["href"].split("/")[-1]
            with fitz.open() as output:
                output.insert_pdf(doc, from_page=index, to_page=index, links=False)
                sheet = output[0]
                # The shared footer places the folio in the bottom half inch.
                # Half-sheet legends already use the empty page style.
                footer = fitz.Rect(
                    0, sheet.rect.height - 36, sheet.rect.width, sheet.rect.height
                )
                words = sheet.get_text("words", clip=footer)
                if words:
                    raise ValueError(f"Unexpected footer in generated {filename}")
                output.save(folder / filename, garbage=4, deflate=True, no_new_id=True)
            return forms.link(item)

        page.write_text(re.sub(r"<!--sheet:([a-zA-Z0-9_-]+)-->", link, text))
