"""Render division C from the shared, already-authored B core plus C-specific pages."""
from pathlib import Path
import re


def replace_once(old, token, replacement):
    if old.count(token) != 1:
        raise ValueError(f"Expected one shared template landmark: {token}")
    return old.replace(token, replacement, 1)


def make_reference(root, slug, appendix):
    b = slug.removesuffix("-c") + "-b"
    core = (root / "events" / b / "2027/source/exam-reference/reference.tex").read_text()
    appendix = appendix.read_text()
    if slug == "circuit-lab-c":
        edits = [
            ("Circuit Lab B", "Circuit Lab C"),
            ("{2027}{5}{circuit-lab-b}", "{2027}{9}{circuit-lab-c}"),
            ("State/National junction and loop balances.", "Junction and loop balances, all tiers."),
            (r"\parttab{5}{Network analysis}: Junction and loop balances, all tiers.\\\hline",
             r"""\parttab{5}{Network analysis}: Junction and loop balances, all tiers.\\
Vector or resistor target & \parttab{6}{Components and resistor design}.\\
State/National extensions & \parttab{7}{Timing and memory}; \parttab{8}{Transistors}; \parttab{9}{Ideal op-amps}.\\\hline"""),
            ("Network calculation is State/National.", "Network calculation is in scope at all levels in C."),
            ("5 · State/National network analysis", "5 · DC network analysis"),
            ("Write at most two unknown node balances", "Write balances at independent unknown nodes"),
            ("chargers, LEDs, protection and switches.", "charger labels, LEDs, source power and SPDT."),
            ("Power labels · Silicon junctions · Comparisons at a glance", "Power labels · Silicon junctions · Source power and SPDT"),
        ]
        core = core.replace(edits[0][0], edits[0][1])
        for a, z in edits[1:]:
            core = replace_once(core, a, z)
        start = core.index(r"\examsection{Which quantity triggers protection?}")
        end = core.index(r"\hypertarget{circuit-tab-3}", start)
        core = core[:start] + (root / "events" / slug / "2027/source/exam-reference/power-devices.tex").read_text() + core[end:]
    elif slug == "thermodynamics-c":
        edits = [
            ("{Thermodynamics B}", "{Thermodynamics C}"),
            ("{Thermodynamics B 2027", "{Thermodynamics C 2027"),
            ("{2027}{6}{thermodynamics-b}", "{2027}{7}{thermodynamics-c}"),
            (r"\hyperlink{p6}{device / scoring 6}", r"\hyperlink{p6}{device / scoring 6} · \hyperlink{p7}{entropy / enthalpy 7}"),
            ("eight scientists. State/National also add blackbodies, radiant exitance, Stefan--Boltzmann and third law.", "eight scientists. State/National also add blackbodies, radiant exitance, Stefan--Boltzmann, third law, entropy and enthalpy. C problems can link several algebraic steps or variables."),
            ("2027 B: heat 100 mL", "2027 C: heat 100 mL"),

            ("2027 B manual, B56--B58", "2027 C manual, C57--C59"),
        ]
        for a, z in edits:
            core = replace_once(core, a, z)
        core, checks = re.subn(r"Rules checked \d{1,2} [A-Z][a-z]{2} \d{4}\.",
                               "Rules checked 30 Nov 2026.", core)
        if checks != 1:
            raise ValueError("Expected one shared Thermodynamics rule-check dateline")
    else:
        raise ValueError(f"Unknown C event: {slug}")
    return replace_once(core, r"\end{document}", appendix + "\n" + r"\end{document}")


if __name__ == "__main__":
    import sys
    root, out = map(Path, sys.argv[1:])
    for slug, stem in (("circuit-lab-c", "circuit-c"), ("thermodynamics-c", "thermo-c")):
        tex = make_reference(root, slug, out / f"{stem}-appendix.tex")
        tex = tex.replace("@@STYLE@@", (root / "shared/exam-reference-style.tex").read_text())
        tex = tex.replace("@@NOTICE@@", str(root / "shared/publication-notice.tex"))
        (out / f"{stem}.tex").write_text(tex)

