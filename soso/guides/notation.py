import re

CIPHER_BLOCK = re.compile(r"<cipher>(.*?)</cipher>", re.S)
PROGRAM_BLOCK = re.compile(r"<program>(.*?)</program>", re.S)
CODE_INLINE = re.compile(r"<code>([^\n]+?)</code>")
PRINT_MATH = {
    "power≈εσA(Tobject^4−Tsurroundings^4)": r"\(\text{power}\approx\varepsilon\sigma A(T_{\mathrm{object}}^4-T_{\mathrm{surroundings}}^4)\)",
    "ηmax=1−Tc/Th": r"\(\eta_{\max}=1-T_{\mathrm{c}}/T_{\mathrm{h}}\)",
    "η=W/Qh": r"\(\eta=W/Q_{\mathrm{h}}\)",
    "W=Qh−Qc": r"\(W=Q_{\mathrm{h}}-Q_{\mathrm{c}}\)",
    "M=εσT^4": r"\(M=\varepsilon\sigma T^4\)",
    "M=σT^4": r"\(M=\sigma T^4\)",
    "ΔU=Q−W": r"\(\Delta U=Q-W\)",
    "W=PΔV": r"\(W=P\Delta V\)",
    "PV=nRT": r"\(PV=nRT\)",
    "Q=mcΔT": r"\(Q=mc\Delta T\)",
    "C=mc": r"\(C=mc\)",
    "Q=mL": r"\(Q=mL\)",
    "Q=Pt": r"\(Q=Pt\)",
}
