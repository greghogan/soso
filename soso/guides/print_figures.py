from __future__ import annotations
import hashlib
from web_figures import dimensions


class PrintFigures:
    def print_figure_width(self, f):
        """Print sizing is independent of authored web sizing and source artwork."""
        stem = f["path"].stem
        if stem.startswith("geometry-"):
            return r"\linewidth"
        if stem.startswith("concept-"):
            return r"\linewidth"
        if stem == "reflector-pattern":
            return "360pt"
        return "300pt"

    def figure_detail(self, f, original):
        """Create a labeled, non-destructive print detail from normalized image bounds."""
        from PIL import Image

        crop = f["detail"]["crop"]
        left, top, right, bottom = crop
        if not (0 <= left < right <= 1 and 0 <= top < bottom <= 1):
            raise ValueError("Invalid figure detail crop: " + f["path"].as_posix())
        digest = hashlib.sha256(
            original.read_bytes() + repr(crop).encode()
        ).hexdigest()[:14]
        target = (
            self.context.BUILD
            / "figure-details"
            / (f["path"].stem + "-" + digest + ".png")
        )
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(original) as image:
                bounds = [
                    round(x * scale)
                    for x, scale in zip(
                        crop, (image.width, image.height, image.width, image.height)
                    )
                ]
                if bounds[0] >= bounds[2] or bounds[1] >= bounds[3]:
                    raise ValueError(
                        "Empty figure detail crop: " + f["path"].as_posix()
                    )
                image.crop(bounds).save(target, "PNG")
        return target

    def figure_tex(self, f, width=None):
        width = width or (
            str(f["print_width_pt"]) + "pt"
            if f.get("print_width_pt")
            else self.print_figure_width(f)
        )
        p = self.art.pdf_asset(f)
        if f.get("detail", {}).get("locator"):
            from field_detail import detail_tex

            return detail_tex(f, p, width, dimensions(p), self.tx)
        # One unbreakable image/caption unit; no floating figure can drift away.
        out = (
            r"\begin{minipage}[t]{" + width + r"}\vspace{0pt}\centering" + "\n"
            if f.get("paired_print")
            else r"\begin{minipage}{" + width + r"}\centering" + "\n"
        )
        options = r"width=\linewidth" + (
            ",height=" + str(f["height_pt"]) + "pt,keepaspectratio"
            if f.get("height_pt")
            else ""
        )
        image = r"\includegraphics[" + options + "]{" + p.as_posix() + "}"
        if f.get("overlay_path"):
            overlay = self.art.pdf_asset({"path": f["overlay_path"]})
            image = (
                r"\leavevmode\hbox{\rlap{"
                + image
                + r"}\includegraphics["
                + options
                + "]{"
                + overlay.as_posix()
                + "}}"
            )
        if f.get("detail"):
            detail = self.figure_detail(f, p)
            out += (
                r"\begin{minipage}[c]{.69\linewidth}\centering"
                + image
                + r"\end{minipage}\hfill"
            )
            out += (
                r"\begin{minipage}[c]{.285\linewidth}\centering\includegraphics[width=\linewidth]{"
                + detail.as_posix()
                + r"}\par{\footnotesize "
                + self.tx(f["detail"]["label"])
                + r"}\end{minipage}"
            )
        else:
            out += image
        out += "\\par\n"
        if f["caption"]:
            out += r"\raggedright" + "\\captiontext{" + self.tx(f["caption"]) + "}\n"
        return out + r"\end{minipage}" + "\n"
