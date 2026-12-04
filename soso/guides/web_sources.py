from __future__ import annotations
from provenance import (
    citation_detail,
)


class WebSources:
    def archive_link_html(self, source, url):
        label = (
            "Archived copy of "
            + self.content.source_title(source)
            + " (Internet Archive)"
        )
        icon_svg = (self.context.SHARED / "internet-archive.svg").read_text().strip()
        icon_svg = icon_svg.replace(
            'role="img"', 'aria-hidden="true" focusable="false" width="14" height="14"'
        )
        return (
            ' <a class="source-archive" href="'
            + self.content.e(url)
            + '" aria-label="'
            + self.content.e(label)
            + '" title="Archived copy (Internet Archive)">'
            + icon_svg
            + "</a>"
        )

    def sources_html(self, lessons):
        wanted = set(sid for d in lessons for sid in self.content.source_ids(d))
        out = '<section class="source-directory" id="sources"><h2>Sources and further reading</h2><p>Source links identify the evidence behind the lessons. Internet access is only needed if you choose to open these external references.</p>'
        if any(self.context.REG.get(sid, {}).get("license_url") for sid in wanted):
            out += self.content.paras(
                "Published photographs may be resized and re-encoded as high-quality WebP or JPEG; individual credits and changes below remain applicable."
            )
        for sid, s in self.context.REG.items():
            if sid not in wanted:
                continue
            title = self.content.e(self.content.source_title(s))
            archive = self.content.source_archive_url(s)
            if archive:
                title = (
                    '<a href="'
                    + self.content.e(s["url"])
                    + '">'
                    + title
                    + "</a>"
                    + self.archive_link_html(s, archive)
                )
            out += (
                '<div class="source-entry" id="source-'
                + self.content.e(sid)
                + '"><div class="source-title">'
                + title
                + "</div>"
            )
            if s.get("url") and not archive:
                out += (
                    '<a href="'
                    + self.content.e(s["url"])
                    + '">'
                    + self.content.e(s["url"])
                    + "</a>"
                )
            if citation_detail(s):
                out += self.content.paras(citation_detail(s))
            if s.get("quotation"):
                out += (
                    "<blockquote>" + self.content.body(s["quotation"]) + "</blockquote>"
                )
            if s.get("note"):
                out += self.content.paras(s["note"])
            if s.get("license_url"):
                out += (
                    '<p><a href="'
                    + self.content.e(s["license_url"])
                    + '">Image license terms</a></p>'
                )
            out += "</div>"
        return out + "</section>"
