from __future__ import annotations
import html, re
from math_notation import protect_notation, restore_notation
from .notation import PRINT_MATH, CIPHER_BLOCK, PROGRAM_BLOCK, CODE_INLINE


class PrintText:
    def tx(self, s):
        if (parts := CODE_INLINE.split(str(s)))[1:]:
            return "".join(
                self.tx(part)
                if index % 2 == 0
                else r"\mbox{\cipherface " + self.content.literal_tex(part) + "}"
                for index, part in enumerate(parts)
            )
        s = html.unescape(str(s))
        math_tokens = {}

        def keep_cipher_token(match):
            key = f"ZZCIPHERTOKEN{len(math_tokens)}ZZ"
            math_tokens[key] = r"\mbox{\texttt{" + match[1] + "}}"
            return key

        s = re.sub(r"<cipher-token>([+−.x]{1,12})</cipher-token>", keep_cipher_token, s)

        def keep_basis_state(match):
            key = f"ZZMATHKET{len(math_tokens)}ZZ"
            math_tokens[key] = r"\(\lvert " + match[1] + r"\rangle\)"
            return key

        s = re.sub(r"\|([01]+)⟩", keep_basis_state, s)
        for expression, value in PRINT_MATH.items():
            key = f"ZZPRINTMATH{len(math_tokens)}ZZ"
            s, count = re.subn(
                re.escape(expression) + r"(?![A-Za-z0-9])", lambda m: key, s
            )
            if count:
                math_tokens[key] = value
        s, notation = protect_notation(s, "latex")
        s = s.replace("\u2011", "-").replace("\u2013", "--").replace("\u2014", "; ")
        s = s.replace("<br/>", "\n").replace("<br>", "\n")
        tags = {
            "<i>": "ZZITALICOPENZZ",
            "<em>": "ZZITALICOPENZZ",
            "<b>": "ZZBOLDOPENZZ",
            "<strong>": "ZZBOLDOPENZZ",
            "</i>": "ZZCLOSEZZ",
            "</em>": "ZZCLOSEZZ",
            "</b>": "ZZCLOSEZZ",
            "</strong>": "ZZCLOSEZZ",
        }
        for a, b in tags.items():
            s = s.replace(a, b)
        # Only strip markup tags, never scientific comparisons such as Q < K.
        s = re.sub(r"</?[A-Za-z][A-Za-z0-9]*(?:\s[^>]*)?/?>", "", s)
        s = re.sub(
            r"(?<=[A-Za-z0-9Α-ω)])\^(-?\d+(?:/\d+)?)", r"ZZSUPOPENZZ\1ZZCLOSEZZ", s
        )
        chars = {
            "\\": r"\textbackslash{}",
            "&": r"\&",
            "%": r"\%",
            "$": r"\$",
            "#": r"\#",
            "_": r"\_",
            "{": r"\{",
            "}": r"\}",
            "~": r"\textasciitilde{}",
            "^": r"\textasciicircum{}",
        }
        s = "".join(chars.get(c, c) for c in s)
        s = (
            s.replace("ZZITALICOPENZZ", r"\emph{")
            .replace("ZZBOLDOPENZZ", r"\textbf{")
            .replace("ZZCLOSEZZ", "}")
            .replace("ZZSUPOPENZZ", r"\textsuperscript{")
        )
        for a, b in [
            ("∝", r"\(\propto\)"),
            ("≠", r"\(\ne\)"),
            ("≈", r"\(\approx\)"),
            ("≤", r"\(\le\)"),
            ("≥", r"\(\ge\)"),
            ("√", r"\(\surd\)"),
            ("−", "-"),
            ("→", r"\(\to\)"),
            ("↔", r"\(\leftrightarrow\)"),
        ]:
            s = s.replace(a, b)
        s = s.replace("=", r"\allowbreak{}\,=\,\allowbreak{}").replace(
            "×", r"\allowbreak{}\,×\,\allowbreak{}"
        )
        for key, value in math_tokens.items():
            s = s.replace(key, value)
        return restore_notation(s, notation)

    def para(self, s):
        def piece(text):
            if (parts := PROGRAM_BLOCK.split(str(text)))[1:]:
                out = []
                for i, chunk in enumerate(parts):
                    if i % 2 == 0:
                        if chunk.strip():
                            out.append(piece(chunk.strip()))
                    else:
                        rows = [
                            r"\noindent\mbox{\strut "
                            + self.content.literal_tex(row)
                            + r"}\par"
                            for row in self.content.program_rows(chunk)
                        ]
                        out.append(
                            r"\begin{samepage}\smallskip\cipherface\small\setlength{\parskip}{0pt}"
                            + "\n"
                            + "\n".join(rows)
                            + "\n"
                            + r"\end{samepage}\smallskip"
                        )
                return "\n\n".join(out)
            parts = CIPHER_BLOCK.split(str(text))
            if len(parts) == 1:
                return self.tx(text)
            out = []
            for i, chunk in enumerate(parts):
                if i % 2 == 0:
                    if chunk.strip():
                        out.append(self.tx(chunk.strip()))
                else:
                    # Emit glyphs directly: don't interpret notation, collapse spaces, or hyphenate.
                    rows = [
                        self.content.literal_tex(row)
                        for row in self.content.cipher_rows(chunk)
                    ]
                    out.append(
                        r"\begin{samepage}\cipherface"
                        + "\n"
                        + "\n".join(r"\noindent\mbox{" + row + r"}\par" for row in rows)
                        + "\n"
                        + r"\end{samepage}"
                    )
            return "\n\n".join(out)

        return "\n\n".join(piece(p) for p in self.content.as_list(s)) + "\n\n"

    def numbered_tex(self, items, last_suffix=""):
        lines = ["\\item " + self.tx(item) for item in items]
        if lines:
            lines[-1] += last_suffix
        return "\\begin{enumerate}\n" + "\n".join(lines) + "\n\\end{enumerate}\n"

    def panel_tex(self, p):
        steps = self.content.numbered_steps(p)
        content = self.numbered_tex(steps) if steps else self.para(p[1])
        kind = self.content.panel_kind(p)
        if kind == "worked":
            head = ("\\workedhead{" + self.tx(p[0]) + "}\n") if p[0] else ""
            return "\\begin{workedbox}\n" + head + content.rstrip() + "\n\\end{workedbox}\n"
        callouts = {
            "safety": ("Gold", "WarmBg", "Safety"),
            "rule": ("Gold", "WarmBg", "Rule check"),
            "print": ("Ink", "SlateBg", "3D-printing note"),
            "theory": ("Teal", "SlateBg", "Why it works"),
        }
        if kind in callouts:
            accent, bg, badge = callouts[kind]
            head = (
                "{\\sffamily\\fontsize{10.5}{13}\\selectfont\\bfseries "
                + self.tx(p[0])
                + "}\\par\\nobreak\\vspace{2pt}\n"
                if p[0]
                else ""
            )
            return (
                "\\begin{calloutbox}{"
                + accent
                + "}{"
                + bg
                + "}{"
                + badge
                + "}\n"
                + head
                + content.rstrip()
                + "\n\\end{calloutbox}\n"
            )
        out = ("\\subhead{" + self.tx(p[0]) + "}\n" if p[0] else "") + content
        # A construction sequence is a usable instruction unit, not isolated steps.
        return (
            r"\begin{samepage}" + out + r"\end{samepage}" + "\n"
            if steps and str(p[0]).lower() in ("construction", "construction sequence")
            else out
        )
