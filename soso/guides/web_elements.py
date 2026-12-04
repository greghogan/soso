from __future__ import annotations
from .model import components
from web_figures import dimensions


class WebElements:
    def figure_html(self, f, extra=""):
        cls = ("wide-figure" if f["wide"] else "compact-figure") + " " + extra
        if f.get("detail", {}).get("locator"):
            from field_detail import detail_html

            return detail_html(
                f, cls, dimensions(self.context.WEB / f["web_path"]), self.content.body
            )
        style = (
            ' style="max-width:' + str(float(f["width_pt"]) * 4 / 3) + 'px"'
            if f.get("width_pt")
            else ""
        )
        image = (
            '<img src="'
            + self.content.e(f["web_path"])
            + '" alt="'
            + self.content.e(f["alt"])
            + '" loading="lazy">'
        )
        if f.get("web_overlay"):
            image = (
                '<span class="annotated-image">'
                + image
                + '<img src="'
                + self.content.e(f["web_overlay"])
                + '" alt="" loading="lazy"></span>'
            )
        return (
            '<figure class="'
            + cls
            + '"'
            + style
            + '><a class="figure-enlarge" href="'
            + self.content.e(f["web_path"])
            + '" title="Open the image at full size">'
            + image
            + "</a>"
            + (
                "<figcaption>" + self.content.body(f["caption"]) + "</figcaption>"
                if f["caption"]
                else ""
            )
            + '<a class="diagram-link" href="'
            + self.content.e(f["web_path"])
            + '">Enlarge image</a></figure>'
        )

    def reference_html(self, d):
        items = []
        for sid in self.content.source_ids(d):
            s = self.context.REG.get(sid)
            if s:
                items.append(
                    '<li><a href="#source-'
                    + self.content.e(sid)
                    + '">'
                    + self.content.e(self.content.source_title(s))
                    + "</a></li>"
                )
            else:
                self.context.MISSING.append("source: " + sid)
        return (
            '<details class="sources"><summary>Sources for this lesson</summary><ul>'
            + "".join(items)
            + "</ul></details>"
            if items
            else ""
        )

    def table_html(self, table):
        heads = table.get("headers", [])
        rows = table.get("rows", [])
        out = '<div class="table-wrap"><table>'
        if heads:
            out += (
                "<thead><tr>"
                + "".join(
                    '<th scope="col">' + self.content.body(x) + "</th>" for x in heads
                )
                + "</tr></thead>"
            )
        out += "<tbody>"
        for row in rows:
            out += (
                "<tr>"
                + "".join(
                    ('<th scope="row">' if i == 0 else "<td>")
                    + self.content.body(cell)
                    + ("</th>" if i == 0 else "</td>")
                    for i, cell in enumerate(row)
                )
                + "</tr>"
            )
        return out + "</tbody></table></div>"

    def extras_html(self, d):
        body = components(d)
        out = self.content.paras(body.paragraphs) if body.paragraphs else ""
        for key, values in body.lists:
            tag = "ol" if key == "steps" else "ul"
            out += (
                "<"
                + tag
                + ">"
                + "".join("<li>" + self.content.body(x) + "</li>" for x in values)
                + "</"
                + tag
                + ">"
            )
        for t in body.tables:
            out += self.table_html(t)
        if d.get("equation"):
            out += '<p class="equation">' + self.content.body(d["equation"]) + "</p>"
        if d.get("note"):
            out += '<aside class="note">' + self.content.paras(d["note"]) + "</aside>"
        return out
