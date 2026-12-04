from __future__ import annotations
from .templates import template
import json, shutil
from opening_plate import opening_plate, plate_tex
from tex_compiler import compile_xelatex
from .worksheets import worksheet_tex


from .print_text import PrintText
from .print_figures import PrintFigures
from .print_lesson import PrintLesson
from .print_bibliography import PrintBibliography


class LatexRenderer(PrintText, PrintFigures, PrintLesson, PrintBibliography):
    def __init__(self, context, content, art):
        self.context = context
        self.content = content
        self.art = art

    def compile_tex(self, tex):
        pdf = compile_xelatex(tex, guide=True)
        dest = self.context.OUT / pdf.name
        shutil.copy2(pdf, dest)
        return dest

    def document(self, title):
        return template("document.tex").substitute(
            notice=(self.context.SHARED / "publication-notice.tex").read_text(),
            style=(self.context.SHARED / "guide-style.tex").as_posix(),
            year=self.tx(self.context.EVENT_YEAR),
            slug=self.context.EVENT.parent.name,
            event=self.tx(self.context.EVENT_NAME),
            title=self.tx(title),
        )

    def render_sheets(self, kind, title, lessons, *, reuse=False):
        forms = [d["worksheet"] for d in lessons if d.get("worksheet")]
        if not forms:
            return None
        tex = self.context.BUILD / (kind + "-worksheets.tex")
        if reuse and tex.with_suffix(".pdf").is_file():
            return tex.with_suffix(".pdf")
        chapter = self.content.chapters(lessons)[-1][0]
        start = (
            self.document(title) + r"\fancyfoot{}\markboth{" + self.tx(chapter) + r"}{}"
        )
        tex.write_text(
            start
            + "".join(worksheet_tex(w, self.tx) for w in forms)
            + r"\end{document}"
            + "\n"
        )
        return compile_xelatex(tex, guide=True)

    def render_pdf(self, kind, title, description, lessons, figmap):
        plate = opening_plate(lessons, self.context.EVENT)
        if plate:
            cover = plate_tex(
                plate,
                self.art.pdf_asset(plate),
                self.context.EVENT_NAME,
                title + " · " + self.context.EVENT_YEAR,
                self.tx,
            )
        else:
            hero = self.art.pdf_asset(
                {
                    "path": (
                        self.context.EVENT / self.context.CONFIG["covers"][kind]
                    ).resolve()
                }
            )
            cover_art = self.context.SRC / "cover-art.json"
            cover_spec = (
                json.loads(cover_art.read_text()).get(kind)
                if cover_art.exists()
                else None
            )
            if cover_spec:
                hero = self.art.pdf_asset(
                    {"path": self.context.EVENT / cover_spec["path"]}
                )
            question = self.context.CONFIG.get("cover_questions", {}).get(
                kind,
                "Where does the energy go?"
                if kind == "study"
                else "What makes an improvement repeatable?",
            )
            purpose = (
                ("Connect the evidence, explain your reasoning, and try a new example.")
                if kind == "study"
                else "Connect each design choice to a prediction, a safe test, and a clear record of evidence."
            )
            purpose = self.context.CONFIG.get("cover_purposes", {}).get(kind, purpose)
            cover = (
                r"\manualcover{"
                + self.tx(self.context.EVENT_NAME)
                + "}{"
                + self.tx(title)
                + "}{"
                + self.tx(description)
                + "}{"
                + hero.as_posix()
                + "}{"
                + self.tx(question)
                + "}{"
                + self.tx(purpose)
                + "}\n"
            )
            if cover_spec or kind in self.context.CONFIG.get("image_led_covers", []):
                cover = cover.replace(r"\manualcover", r"\imageledcover")
        interactive = self.context.CONFIG.get("interactive_descriptions", {}).get(
            kind,
            "The companion offline edition contains the same reading and explanations.",
        )
        out = (
            self.document(title)
            + cover
            + template("intro.tex").substitute(
                interactive=self.tx(interactive), year=self.tx(self.context.EVENT_YEAR)
            )
        )
        for chapter, ds in self.content.chapters(lessons):
            head = "\\chapterlabel{" + self.tx(chapter) + "}\n"
            out += "".join(
                self.lesson_tex(d, figmap[d["id"]], head if i == 0 else "")
                for i, d in enumerate(ds)
            )
        for d in lessons:
            if d.get("worksheet"):
                out += worksheet_tex(d["worksheet"], self.tx)
        out += self.backmatter_tex(lessons) + r"\end{document}" + "\n"
        tex = self.context.BUILD / (kind + "-guide.tex")
        tex.write_text(out)
        return self.compile_tex(tex)

    def equations_tex(self, d, index):
        return "".join(
            r"\[" + x["tex"] + r"\]" + "\n" for x in self.content.equations(d, index)
        )
