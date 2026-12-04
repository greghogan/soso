"""Compile an authored guide or exam reference and retain its TeX diagnostics."""
import os
from pathlib import Path
import re
import subprocess
import time


TYPESETTING_WARNING = re.compile(r"Overfull|Missing character|LaTeX Font Warning|undefined references")
RERUN = ("Rerun to get cross-references right", "Rerun to get outlines right")


def _run(command, cwd, env, log, description):
    with log.open("w") as stream:
        try:
            result = subprocess.run(command, cwd=cwd, env=env, stdout=stream, stderr=subprocess.STDOUT)
        except FileNotFoundError as error:
            raise RuntimeError(f"{description} requires {command[0]}. Use the repository Docker builder.") from error
    output = log.read_text(errors="replace")
    if result.returncode:
        lines = output.splitlines()
        start = next((i for i, line in enumerate(lines) if line.startswith("!")), max(len(lines) - 8, 0))
        detail = "\n".join(lines[start:start + 8])
        raise RuntimeError(f"{description} failed (exit {result.returncode}). See {log}\n{detail}")
    return output


def _guide_format(cache, env):
    cache.mkdir(parents=True, exist_ok=True)
    env.update(TEXMF="{/usr/share/texlive/texmf-dist,/usr/share/texmf}",
               TEXMFVAR=str(cache), TEXMFCACHE=str(cache), XDG_CACHE_HOME=str(cache))
    fmt = cache / "xelatex.fmt"
    if not fmt.is_file():
        try:
            _run(["xetex", "--ini", "--etex", "--interaction=nonstopmode", "--halt-on-error",
                  "--jobname=xelatex", "--progname=xelatex", r"\input xelatex.ini"],
                 cache, env, cache / "init-output.log", "XeLaTeX format initialization")
        except RuntimeError:
            fmt.unlink(missing_ok=True)
            raise
    return fmt


def compile_xelatex(tex, *, guide=False, system_font_maps=False):
    """References use two strict passes. Long guides may need up to five for their index."""
    tex = Path(tex).resolve()
    out = tex.parent
    env = os.environ.copy()
    if system_font_maps:
        maps = Path("/var/lib/texmf/fonts/map")
        if maps.is_dir():
            env["TEXFONTMAPS"] = str(maps) + "//:" + env.get("TEXFONTMAPS", "")
    command = ["xelatex", "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error"]
    if guide:
        command.append("--fmt=" + str(_guide_format(out / "tex-cache", env)))
    command.extend(["-output-directory=" + str(out), str(tex)])
    max_passes = 5 if guide else 2
    for number in range(1, max_passes + 1):
        log = out / (f"{tex.stem}-pass-{number}.log" if guide else f"build-{number}.log")
        print(f"[build progress] {tex.name}, XeLaTeX pass {number}.", flush=True)
        started = time.monotonic()
        output = _run(command, None if guide else out, env, log, f"{tex} pass {number}")
        print(f"[build progress] {tex.name}, pass {number} finished in {time.monotonic() - started:.1f}s.",
              flush=True)
        if number >= 2 and (not guide or not any(message in output for message in RERUN)):
            break
    else:
        raise RuntimeError(f"Cross-references in {tex} did not stabilize after {max_passes} passes. See {log}")
    if not guide:
        # Some TeX diagnostics appear only in the native transcript.
        transcript = tex.with_suffix(".log")
        for path, contents in [(log, output), (transcript, transcript.read_text(errors="replace"))]:
            warning = next((line for line in contents.splitlines() if TYPESETTING_WARNING.search(line)), None)
            if warning:
                raise RuntimeError(f"{tex} pass {number}: {warning}\nSee {path}")
    return tex.with_suffix(".pdf")
