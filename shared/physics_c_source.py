"""Assemble a common reference with named division-specific blocks."""
from pathlib import Path
import re

BLOCK = re.compile(r'^%<division:([a-z-]+)>\n(.*?)^%</division>\n', re.M|re.S)


def make_reference(root, slug, appendix):
    edition = appendix.parents[2]
    local = edition/'source/exam-reference'
    core = root/'events'/(slug.removesuffix('-c')+'-b')/edition.name/'source/exam-reference/reference.tex'
    template = core.read_text()
    choices = BLOCK.findall((local/'division-c.tex').read_text())
    power = local/'power-devices.tex'
    if power.is_file():
        choices.append(('power-devices',power.read_text()))
    values = dict(choices)
    expected = [key for key, _ in BLOCK.findall(template)]
    if not expected or len(values)!=len(choices) or sorted(values)!=sorted(expected):
        raise ValueError(f'{slug}: division sections must match {expected}')
    text = BLOCK.sub(lambda match:values[match[1]],template)
    end = r'\end{document}'
    if text.count(end)!=1 or '%<division:' in text:
        raise ValueError(f'{slug}: malformed reference')
    return text.replace(end,appendix.read_text()+'\n'+end)
